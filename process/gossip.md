## Gossip 和私有数据分发

> 源码版本：Fabric v3.1.5

Peer 之间通过 Gossip 通信，用途包括发现成员、分发私有数据和同步区块。**在 v3.x 的示例配置中，区块由各 Peer 直接从排序服务拉取，Gossip 主要用于成员发现和私有数据。** 使用私有数据或服务发现时，仍然必须正确配置 Gossip。

### 建立连接

Peer 通过两种方式认识其他节点：

* **本组织的节点：** 启动时连接 `peer.gossip.bootstrap` 中的地址。对方必须属于同一组织，否则拒绝连接。
* **其他组织的节点：** 加入通道后，由 `gossip/gossip/gossip_impl.go#Node.learnAnchorPeers()` 连接通道配置中的锚节点（anchor peer）。

双方建立连接时，`gossip/comm/comm_impl.go#commImpl.authenticateRemotePeer()` 交换并验证身份：检查对方的证书和签名；启用 TLS 时，还要确认消息中的 TLS 证书哈希与当前连接一致，防止身份被冒用。

### 发现成员

`gossip/discovery/discovery_impl.go#gossipDiscoveryImpl` 维护成员列表：

* `periodicalSendAlive()` 定期发送签名的心跳消息，默认每 5 秒一次；
* `periodicalCheckAlive()` 把超过 25 秒没有心跳的节点标记为离线；
* `periodicalReconnectToDead()` 定期尝试重新连接离线的节点。

节点还会在通道内广播自己的状态，包括账本高度，以及已安装且本组织已批准的链码。服务发现根据这些信息选择背书节点。

#### 跨组织通信

`peer.gossip.externalEndpoint` 是向其他组织公开的地址。**没有设置时，其他组织不会知道该节点**，也就无法向它请求私有数据，服务发现的结果中也没有它。

跨组织通信还要求通道中至少配置一个可以访问的锚节点，建议每个组织都至少配置一个。`Node.disclosurePolicy()` 控制成员信息的转发范围：向其他组织只转发本组织和对方组织的成员，不包括第三方组织，并去除内部地址。

### 分发私有数据

私有数据集合（private data collection）规定哪些组织可以保存数据的原文。原文不进入交易，而是在成员节点之间直接传输。例外的情况是，非成员组织的节点也可以为只写入、不读取私有数据的交易背书，这时它会得到原文。因此，应只选择可信的组织背书。

下图中，蓝色粗线表示原文，交易和区块只含哈希。

![私有数据的原文和哈希分别经过哪里](_images/private_data.svg)

#### 背书时推送

背书节点执行完交易后，由 `gossip/service/gossip_service.go#GossipService.DistributePrivateData()` 把原文推送给其他节点，再存入本地的临时存储（transient store）。集合配置中的两个参数控制推送的数量：

* `requiredPeerCount`：必须确认收到的节点数。这些节点在发送前就已选定，其中任何一个没有确认，背书就会失败，即使其他节点已经收到；
* `maxPeerCount`：最多推送给这么多节点。

`gossip/privdata/distributor.go#distributorImpl.disseminationPlanForMsg()` 选择节点：先从每个有权访问的组织随机选一个，仍有名额时，再从剩余节点中随机选择。

`requiredPeerCount` 为 0 时，推送失败只记录警告日志，背书仍然成功。如果背书节点又在提交前发生故障，**数据可能永久丢失**，链上只留下哈希。因此，生产环境应至少设为 1。

#### 提交时获取

Peer 提交区块前，`gossip/privdata/pvtdataprovider.go#PvtdataProvider.RetrievePvtdata()` 收集本节点有权保存的原文，查找顺序见 [Peer 提交区块过程](peer_commit.md)。

向其他节点请求时，由 `gossip/privdata/pull.go#puller` 处理：

* 请求方根据集合策略选择节点。集合设置了 `blockToLive` 时，只要有一个候选节点已经清除或即将清除该数据，就不再请求，区块在缺少该数据的情况下提交；
* 响应方的 `filterNotEligible()` 检查请求方是否属于集合成员，不符合时不返回数据；
* 请求方计算收到数据的哈希，与区块中的哈希比较，不一致时不使用，留待后台补齐。

因此，其他节点无法用伪造的数据通过检查。

#### 后台补齐

`gossip/privdata/reconcile.go#Reconciler` 定期从账本取得缺失数据的列表，向其他成员请求，核对哈希后补写到私有数据库和状态数据库。默认每分钟运行一次，每批最多处理 10 个区块，优先处理最新的区块。

一次没有取得的数据会移到低优先级列表，默认每 60 分钟重试一次。如果当时没有任何符合条件的节点在线，数据留在原列表中，下一分钟继续重试。

以下情况也由该机制处理：

* 新组织加入集合后，获取以前的私有数据；
* 通过快照加入通道后，获取快照中只有哈希的数据。

### 同步区块

以下两项功能在示例配置中默认关闭：

| 配置 | 功能 |
|---|---|
| `peer.deliveryclient.blockGossipEnabled` | 收到新区块后，转发给本组织的其他节点 |
| `peer.gossip.state.enabled` | 落后时，从通道内的其他节点批量获取区块 |

状态同步由 `gossip/state/state.go#GossipStateProviderImpl.antiEntropy()` 实现：定期比较本节点与其他节点的账本高度，落后时调用 `requestBlocksInRange()` 分批请求缺少的区块。

由哪些节点从排序服务拉取区块，由以下两个参数决定，**不能同时设为 true，否则 Peer 初始化通道时会崩溃退出**：

* `peer.gossip.orgLeader`：本节点固定从排序服务拉取区块，默认为 true；
* `peer.gossip.useLeaderElection`：由本组织的节点选举一个领导者拉取区块，默认为 false。

如果只让部分节点连接排序服务，需要启用上述功能，否则其他节点收不到区块。转发用于新区块，状态同步用于补齐遗漏的区块，一般应同时启用。SmartBFT 通道默认不支持转发，`blockGossipEnabled` 不起作用，只能依靠状态同步。

### 常见问题

| 现象 | 检查内容 |
|---|---|
| 看不到其他组织的节点 | 锚节点、`externalEndpoint` 和网络连接 |
| 背书时提示符合条件的节点不足 | 集合的 `requiredPeerCount`，以及成员节点是否在线 |
| 提交区块很慢，日志提示缺少私有数据 | 成员节点之间能否连接，`maxPeerCount` 是否过小 |
| 节点不再收到新区块 | `orgLeader`、`useLeaderElection`、`blockGossipEnabled` 和 `state.enabled` 的组合 |

### 与早期版本的差异

* **v2.5：** 私有数据的分发过程基本相同。示例配置中 `blockGossipEnabled` 为 true，节点会转发区块。
* **v1.4：** 示例配置使用领导者选举，由领导者拉取区块后转发给其他节点。私有数据的补齐从 v1.4 开始提供，当时没有低优先级列表。
