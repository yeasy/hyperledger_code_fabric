## Orderer 节点对排序后消息的处理

> 源码版本：Fabric v3.1.5

`Broadcast` 接收的消息会交给共识模块，由它确定顺序、生成区块并写入账本。Fabric v3.x 提供 Raft 和 SmartBFT 两种共识模块。

**两者都先生成区块，再对区块达成共识。** 早期的 Kafka 模块则相反，先对单条消息排序，再由各节点分别切割区块。

### Raft

Raft 模块基于 etcd 的 Raft 库实现。每个通道运行一个独立的 Raft 集群，核心是 `orderer/consensus/etcdraft/chain.go#Chain.run()` 中的主循环，过程如下图所示。图中的白色方框是协程，连线上的名称是协程之间的通道。

![Raft 排序节点内部的协程和通道](_images/orderer_raft_run.svg)

#### 接收和复查消息

`Order()` 和 `Configure()` 都调用 `orderer/consensus/etcdraft/chain.go#Chain.Submit()`，把消息送入 `submitC`：

* 本节点是领导者时，直接处理消息；
* 本节点是跟随者时，由 `forwardToLeader()` 转发给领导者；
* 当前没有领导者时，返回错误。

领导者调用 `ordered()` 处理消息。如果消息检查之后通道配置发生了变化，则重新检查，不符合要求的消息直接丢弃。

#### 切割区块

普通消息由 `orderer/common/blockcutter/blockcutter.go#receiver.Ordered()` 切割，规则如下：

* 消息本身大于 `PreferredMaxBytes` 时，先切割已有的消息，再让该消息单独成块；
* 加入该消息会使总大小超过 `PreferredMaxBytes` 时，先切割已有的消息，再把该消息放入新的一批；
* 消息条数达到 `MaxMessageCount` 时，立即切割。

剩余消息等待 `BatchTimeout` 到期后切割。计时从第一条待切割的消息开始。因总大小超限而切割时不重新计时，新的一批可能提前切割。

配置消息先切割已有的消息，再单独成块。

#### 提议区块

`propose()` 调用 `orderer/consensus/etcdraft/blockcreator.go#blockCreator.createNextBlock()`，在上一个区块的基础上生成新区块，交给 Raft 节点复制。领导者不必等前一个区块提交，就可以提议下一个区块。

以下情况会暂停接收新消息，`Broadcast` 随之阻塞：

* 未提交的区块数达到 `MaxInflightBlocks`；
* 配置区块尚未提交，或成员变更尚未完成；
* 新当选的领导者仍在处理前任遗留的区块。

领导者失去领导权时，丢弃尚未切割的消息和尚未提议的区块，因此客户端可能需要重新提交。

#### 持久化和复制

`orderer/consensus/etcdraft/node.go#node.run()` 处理 Raft 库产生的结果：先把日志条目写入 WAL，再把已提交的条目送入 `applyC`，最后向其他节点发送消息。写入 WAL 的时间超过选举超时的一半时，会记录警告日志，因为**磁盘过慢可能引发重新选举**。

#### 写入账本

多数节点保存日志条目后，条目即为已提交。每个节点的 `apply()` 从中取出区块，再由 `writeBlock()` 写入账本。`appliedIndex` 记录已处理的位置，防止重启后重复写入。

`orderer/common/multichannel/blockwriter.go#BlockWriter` 负责写入：

* 普通区块由 `WriteBlock()` 异步写入。它会等待上一个区块写完，因此同时最多有一个区块正在写入。
* 配置区块由 `WriteConfigBlock()` 处理，先更新通道配置，再同步写入。

写入前，`addBlockSignature()` 用本节点的身份对区块签名。从其他节点拉取的区块已有签名，不再重新签名。因此，各节点账本中同一区块的交易和区块头相同，元数据中的签名可能不同。

如果配置区块增加或移除了共识节点，领导者还会提议 Raft 成员变更。变更完成后，才继续接收消息。

#### 快照与追赶

累计写入的数据超过 `SnapshotIntervalSize` 时，节点生成快照，清理较早的日志。快照只包含最后一个区块，不包含完整账本。

落后的节点如果收到快照，由 `catchUp()` 从其他节点逐个拉取缺少的区块。

### SmartBFT

SmartBFT 能容忍节点的恶意行为。集群有 n 个节点时，最多容忍 f = ⌊(n - 1) / 3⌋ 个故障节点，法定数量为 ⌈(n + f + 1) / 2⌉。例如，4 个节点可容忍 1 个，法定数量为 3。

共识协议由 [SmartBFT 库](https://github.com/hyperledger-labs/SmartBFT)实现，`orderer/consensus/smartbft/chain.go#BFTChain` 负责与 Fabric 对接。下图以 4 个节点为例，其中一个没有响应。

![SmartBFT 通道中 4 个节点对一个区块达成一致](_images/orderer_bft_decide.svg)

#### 接收请求

`orderer/consensus/smartbft/chain.go#BFTChain.Order()` 必要时重新检查消息，然后把消息放入本地请求池。SmartBFT 不使用 `blockcutter`，由领导者从自己的请求池中取出一批请求。

客户端通常把交易发给所有节点，因此每个节点的请求池中都有该交易。如果领导者迟迟不处理：

1. 等待超过 `RequestForwardTimeout` 后，节点把请求转发给领导者；
2. 再等待 `RequestComplainTimeout` 后，节点投诉领导者。投诉的节点足够多时，集群执行视图变更（view change），更换领导者；
3. 再等待 `RequestAutoRemoveTimeout` 后，从请求池中删除该请求。

超过 `LeaderHeartbeatTimeout` 没有收到领导者的心跳时，节点也会投诉领导者。

SmartBFT 库支持定期轮换领导者，但 Fabric v3.1.5 要求关闭该功能。

#### 达成共识

1. **PrePrepare：** 领导者调用 `orderer/consensus/smartbft/assembler.go#Assembler.AssembleProposal()` 生成区块并广播。
2. **Prepare：** 各节点调用 `orderer/consensus/smartbft/verifier.go#Verifier.VerifyProposal()`，检查哈希链、元数据和每一笔交易的签名与权限。通过后广播 Prepare 消息。
3. **Commit：** 收到法定数量的 Prepare 消息后，节点对区块签名，广播 Commit 消息。
4. 收到法定数量的 Commit 消息后，共识完成。

上述数量都包含本节点自己的消息。**每个节点都会验证领导者提议的区块**，这与 Raft 不同：Raft 的跟随者信任领导者，不检查区块内容。

#### 写入账本

`BFTChain.Deliver()` 把收集到的签名写入区块元数据，再通过 `BlockWriter` 写入账本。区块已带有签名，`BlockWriter` 不再添加本节点的签名。

Peer 收到区块后，根据 `/Channel/Orderer/BlockValidation` 策略检查签名。SmartBFT 通道的策略要求法定数量的共识节点签名，由 `configtxgen` 在生成创世区块时调用 `common/policies/bft.go#EncodeBFTBlockVerificationPolicy()` 写入。以后变更共识节点时，配置更新中必须包含相应的新策略，否则会被拒绝。在 Raft 通道的示例配置中，只需要一个排序节点签名。

落后的节点通过同步器拉取区块。`General.Cluster.ReplicationPolicy` 默认为 `consensus`，使用 `BFTSynchronizer`：从一个节点拉取区块，同时向其他节点核对区块头，防止该节点扣留区块。

### 与早期版本的差异

* **v2.5：** 有 Raft 以及已弃用的 Solo 和 Kafka，没有 SmartBFT。Raft 的处理过程与 v3.1.5 基本相同。
* **v1.4：** Kafka 模块从 Kafka 分区中读取消息，每个节点各自切割区块。

v1.4 中 Kafka 处理过程的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/orderer_consume_msg.md)。
