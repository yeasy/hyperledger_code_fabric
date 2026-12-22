## Peer 加入通道

> 源码版本：Fabric v3.1.5

Peer 加入通道后，才能保存该通道的账本并为其中的交易背书。加入操作只影响当前 Peer，**不会产生交易，也不经过排序服务**。

Peer 可以从创世区块加入，也可以从账本快照加入。

### 从创世区块加入

执行以下命令：

```bash
peer channel join -b mychannel.block
```

没有创世区块文件时，可以先从排序服务下载。不指定 `-o` 时，命令改从 Peer 获取区块：

```bash
peer channel fetch 0 mychannel.block -c mychannel -o orderer.example.com:7050
```

#### 客户端发送请求

`internal/peer/channel/join.go` 中的 `join()` 构造对配置系统链码 `cscc` 的调用，参数为 `JoinChain` 和创世区块。`executeJoin()` 对提案签名，发给目标 Peer 的 `ProcessProposal` 接口。提案没有指定通道，因为此时 Peer 上还没有该通道。

#### Peer 处理请求

提案经过 [背书过程](peer_endorse.md)中的检查后，由 `core/scc/cscc/configure.go#PeerConfiger.InvokeNoShim()` 处理：

1. 解析创世区块，取得通道 ID。
2. `validateConfigBlock()` 检查区块格式，并确认本节点支持通道要求的能力。
3. 检查访问控制策略。请求者默认必须是本组织的管理员。
4. 调用 `core/peer/peer.go#Peer.CreateChannel()` 创建通道。

`CreateChannel()` 依次完成以下工作：

1. `core/ledger/ledgermgmt/ledger_mgmt.go#LedgerMgr.CreateLedger()` 创建账本，提交创世区块。
2. `createChannel()` 根据通道配置创建策略管理器、MSP、交易验证器和临时存储，最后调用 `gossip/service/gossip_service.go#GossipService.InitializeChannel()`，启动该通道的状态同步、私有数据处理和区块接收。本节点负责拉取区块时，开始连接排序服务。
3. `initChannel()` 把该通道的链码信息交给 Gossip，供服务发现使用。链码定义在打开账本时已载入缓存，系统链码在 Peer 启动时已统一部署。

命令返回成功，只表示通道已创建。Peer 还要拉取并[提交已有的区块](peer_commit.md)，追上最新高度后才能正常背书。可以用 `peer channel getinfo -c mychannel` 查看当前高度。

#### 重启后恢复

加入信息保存在账本中，不必重复加入。Peer 启动时，`core/peer/peer.go#Peer.Initialize()` 打开所有账本，逐个恢复通道。

### 从快照加入

通道的历史区块很多时，从创世区块开始处理耗时较长。从 v2.3 起，Peer 可以用快照加入。快照目录必须位于 Peer 所在的机器上：

```bash
peer channel joinbysnapshot --snapshotpath <快照目录>
```

对应 `cscc` 的 `JoinChainBySnapshot` 操作，由 `core/peer/peer.go#Peer.CreateChannelFromSnapshot()` 处理。该命令发出请求后立即返回，Peer 在后台导入，可以用 `peer channel joinbysnapshotstatus` 查看导入是否仍在进行。该命令不显示导入结果，结束后应使用 `peer channel list` 确认通道已加入，失败原因见 Peer 日志。

这种方式有以下限制：

* **本节点没有快照之前的区块**，也无法查询更早的历史；
* 快照不包含私有数据的原文，需要由其他节点补齐；
* 导入期间，不能创建其他通道的账本。

Peer 只核对快照文件的哈希，不重新执行历史交易。因此，应当从可信的 Peer 获取快照，并与其他组织比较快照的哈希。

### 与早期版本的差异

* **v2.5：** 加入过程基本相同。
* **v1.4：** 只能从创世区块加入。

v1.4 的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/channel_join.md)。
