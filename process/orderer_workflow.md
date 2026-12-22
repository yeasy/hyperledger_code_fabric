## 排序服务核心原理和工作过程

> 源码版本：Fabric v3.1.5

排序服务（Ordering Service）接收客户端提交的交易，按通道确定交易顺序，打包成区块，再分发给 Peer 节点。**它只负责排序，不执行链码，也不判断交易是否有效**，验证由 Peer 完成。

下图对照两种共识机制下一笔交易的路径，主要区别是交易发给哪些节点、谁检查区块，以及区块带有几个签名。

![Raft 与 SmartBFT 通道中一笔交易的路径](_images/orderer_workflow.svg)

### 对外接口

排序节点（Orderer）实现了 `AtomicBroadcast` gRPC 服务，对外提供两个双向流接口：

* `Broadcast`：客户端提交交易或配置更新，见 [Broadcast 请求的处理](orderer_broadcast.md)；
* `Deliver`：Peer 或客户端按范围拉取区块，见 [Deliver 请求的处理](orderer_deliver.md)。

加入、移除和查询通道由单独的管理服务提供。从 v3.1.2 起，该服务还可以提交配置更新和获取区块。

### 通道与共识模块

每个排序节点用 `orderer/common/multichannel/registrar.go#Registrar` 管理通道。节点在通道中的角色有两种：

* **共识节点（consenter）：** 参与共识，对应一个 `orderer/common/multichannel/chainsupport.go#ChainSupport` 对象。它包含该通道的配置、账本、消息处理器、消息切割器、区块写入器和共识模块。
* **跟随者（follower）：** 不参与共识，只从其他排序节点拉取区块，对应 `orderer/common/follower/follower_chain.go#Chain`。

跟随者不处理 `Broadcast` 和 `Deliver` 请求。当它从配置区块中发现自己已成为共识节点，会调用 `orderer/common/multichannel/registrar.go#Registrar.SwitchFollowerToChain()` 切换角色。Raft 通道的共识节点被移出通道后，则通过 `Registrar.SwitchChainToFollower()` 切换为跟随者。SmartBFT 节点被移出后只停止共识，重启后才成为跟随者。

共识模块以插件形式实现 `orderer/consensus/consensus.go#Chain` 接口，由通道配置中的 `ConsensusType` 选择：

| | Raft | SmartBFT |
|---|---|---|
| 配置值 | `etcdraft` | `BFT` |
| 源码目录 | `orderer/consensus/etcdraft` | `orderer/consensus/smartbft` |
| 容错类型 | 节点崩溃 | 节点崩溃或恶意行为 |
| 可容忍的故障节点数 | 不到一半 | 不到三分之一 |
| 区块上的签名 | 单个排序节点的签名 | 法定数量的节点签名 |
| 通道能力要求 | 无特殊要求 | `V3_0` |

### 一笔交易的路径

1. 客户端把带有背书的交易发给排序服务。使用 Fabric Gateway 时，由 Peer 代为提交。
    * Raft 通道：发给一个排序节点，该节点不可用时再尝试其他节点。
    * SmartBFT 通道：由 `internal/pkg/gateway/submit.go` 发给所有排序节点，收到法定数量的成功响应后返回。单个节点可能丢弃交易，因此不能只依赖一个节点。
2. 排序节点检查消息大小、签名者证书和通道写权限，再把消息交给共识模块。
3. 共识模块确定消息顺序，生成区块，见 [排序后消息的处理](orderer_consume_msg.md)。
4. 每个共识节点把区块追加到本地账本。
5. Peer 通过 `Deliver` 拉取区块，见 [Peer 提交交易](peer_commit.md)。

### 切割区块

配置交易总是单独成块。普通交易由领导者合并，满足以下任一条件时切割成块。

| 条件 | Raft 使用的配置 | SmartBFT 使用的配置 |
|---|---|---|
| 达到消息条数 | `BatchSize.MaxMessageCount` | `BatchSize.MaxMessageCount` |
| 达到字节数 | `BatchSize.PreferredMaxBytes` | `BatchSize.AbsoluteMaxBytes` |
| 达到等待时间 | `BatchTimeout` | `SmartBFT.RequestBatchMaxInterval` |

**从 Raft 迁移到 SmartBFT 后，`PreferredMaxBytes` 和 `BatchTimeout` 不再控制出块**，需要检查对应的 SmartBFT 参数。

### 与早期版本的差异

* **v2.5：** 源码中仍有 Solo 和 Kafka 共识模块，但已弃用；没有 SmartBFT；仍支持系统通道。
* **v1.4：** 早期的 1.4 版本主要使用 Kafka，1.4.1 引入 Raft。使用 Kafka 时，每个排序节点从 Kafka 分区中读取消息，各自切割区块，并用 TTC 消息统一超时切割的位置。

v1.4 的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/orderer_workflow.md)。
