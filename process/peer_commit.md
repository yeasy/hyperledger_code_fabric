## Peer 提交区块过程

> 源码版本：Fabric v3.1.5

Peer 从排序服务接收区块，验证其中的交易，再写入本地账本。**区块中的交易无论是否有效都会保存，但只有有效交易才会更新世界状态。**

下图列出提交一个区块的五个阶段。交易的签名和背书可以并发检查，读写冲突的检查和写入存储则必须按顺序进行。

![一个区块从接收到写入的过程](_images/peer_commit.svg)

### 接收区块

`core/deliverservice/deliveryclient.go#deliverServiceImpl.StartDeliverForChannel()` 根据通道的共识类型创建接收客户端：

* Raft 通道使用 `common/deliverclient/blocksprovider/deliverer.go#Deliverer`，从一个排序节点拉取区块，出错时更换节点。
* SmartBFT 通道默认使用 `common/deliverclient/blocksprovider/bft_deliverer.go#BFTDeliverer`，从一个节点拉取区块，同时从其他节点拉取区块头。如果其他节点已有新区块，而当前节点迟迟没有发送，则更换节点。

收到区块后，`common/deliverclient/block_verification.go#BlockVerificationAssistant.VerifyBlock()` 检查区块编号是否连续、哈希链是否正确，以及排序节点的签名是否满足 `BlockValidation` 策略。

通过验证的区块由 `core/deliverservice/gossip_block_handler.go#GossipBlockHandler.HandleBlock()` 放入缓冲区。**在 v3.x 的示例配置中，每个 Peer 都直接从排序服务拉取区块**，不再通过 Gossip 转发（`peer.deliveryclient.blockGossipEnabled` 为 false）。

`gossip/state/state.go#GossipStateProviderImpl.deliverPayloads()` 按编号从缓冲区依次取出区块，交给 `gossip/privdata/coordinator.go#coordinator.StoreBlock()`。同一通道的区块逐个处理，不会并行提交。

### 验证交易

`core/committer/txvalidator/router.go#ValidationRouter.Validate()` 根据通道能力选择验证器。启用 `V2_0` 或更高的应用能力时，使用 `core/committer/txvalidator/v20/validator.go#TxValidator.Validate()`。

验证器并发检查区块中的交易，并发数由 `peer.validatorPoolSize` 指定，默认等于 CPU 核数。每笔交易依次检查：

1. `core/common/validation/msgvalidation.go#ValidateTransaction()` 检查交易格式、创建者的证书和签名，以及交易 ID 的计算是否正确。
2. 交易 ID 在账本中不存在。
3. `core/committer/txvalidator/v20/plugindispatcher/dispatcher.go#dispatcherImpl.Dispatch()` 检查背书。交易写入了多个链码的数据时，要分别满足每个链码的背书策略。

背书检查由链码定义指定的验证插件完成，默认为 `vscc`，对应 `core/handlers/validation/builtin/default_validation.go#DefaultValidation.Validate()`。键级背书策略和私有数据集合的背书策略也在这里检查。

验证器只把通过上述检查的交易 ID 写入 `txidArray`。其中 ID 相同的，按区块顺序保留第一笔继续检查，其余标记为 `DUPLICATE_TXID`。结果写入区块元数据的 `TRANSACTIONS_FILTER`，每笔交易对应一个验证码。

配置交易通过检查后，会立即应用到通道资源。

### 收集私有数据

公开的读写集只包含私有数据的哈希，原始数据要另行获取。`gossip/privdata/pvtdataprovider.go#PvtdataProvider.RetrievePvtdata()` 先确定本组织有权保存哪些数据，再依次从以下位置查找：

1. 随区块一起收到的数据；
2. 本地临时存储，背书时可能已经保存；
3. 同一私有数据集合的其他成员节点。

从其他节点获取的最长时间由 `peer.gossip.pvtData.pullRetryThreshold` 指定，示例值为 60 秒。**超时后，区块仍会提交**，缺少的数据记录在案，由 `gossip/privdata/reconcile.go#Reconciler` 在后台补齐。

因此，如果大量交易的私有数据没有及时分发，区块提交会明显变慢。

### 提交到账本

`core/ledger/kvledger/kv_ledger.go#kvLedger.CommitLegacy()` 调用 `commit()`，完成以下步骤。

#### 检查读写冲突

`core/ledger/kvledger/txmgmt/validation/validator.go#validator.validateAndPrepareBatch()` 按交易在区块中的顺序，对前面判定有效的交易做多版本并发控制（MVCC）检查：

* `validateReadSet()` 比较读集中每个键的版本与当前版本，不一致时标记为 `MVCC_READ_CONFLICT`；
* `validateRangeQueries()` 重新执行范围查询，结果发生变化时标记为 `PHANTOM_READ_CONFLICT`；
* `validateNsHashedReadSets()` 检查私有数据的读集。

同一区块中，多笔交易都读取并修改同一个键，**最多一笔能通过**。一笔通过后，它的写入列入本批更新，后面的交易即使读的是当前版本，也会判为冲突。只有前面有效交易的写入才算数。例如，当前版本为 2，第一笔交易读的是版本 1，检查不通过。第二笔读的是版本 2，仍有可能通过。

富查询（rich query）不会重新执行。查询返回的键仍会检查版本，但无法发现新增的符合条件的键，因此需要提交的交易不应依赖富查询结果的完整性。私有数据的范围查询和富查询结果不写入读集，只能用于只读交易，同一笔交易中还有写入时会报错。

#### 写入存储

有效交易的写集合并为一批更新后，依次写入：

1. 计算提交哈希，写入区块元数据。它由验证码、状态更新和上一个提交哈希计算得出，可用于比较各 Peer 的状态是否一致。
2. `commitToPvtAndBlockStore()` 先保存私有数据，再把区块追加到区块文件。
3. `core/ledger/kvledger/txmgmt/txmgr/lockbased_txmgr.go#LockBasedTxMgr.Commit()` 更新状态数据库，支持 GoLevelDB 和 CouchDB。更新期间持有 `commitRWLock` 的写锁，新的模拟执行需要等待。
4. 更新历史数据库。`ledger.history.enableHistoryDatabase` 设为 false 时跳过。

**区块文件是恢复的依据。** 如果写入区块后节点停机，状态数据库和历史数据库会落后。下次启动时，`recoverDBs()` 用区块文件中的数据补齐。

### 提交后的通知

`sendCommitNotification()` 把每笔交易的验证码发给 Gateway 服务，客户端的 `CommitStatus` 请求由此得到结果。通过事件服务监听区块的客户端，也会收到新区块。

提交成功后，节点在后台清理临时存储中已经用过的私有数据。

### 处理失败

交易无效不影响区块提交。以下情况则不同：

* 验证插件无法执行，例如访问数据库出错时，节点停止处理该通道的后续区块；
* 其他提交错误会使 Peer 进程崩溃，避免在状态不确定时继续运行。

### 常见验证码

| 验证码 | 含义 |
|---|---|
| `VALID` | 交易有效 |
| `ENDORSEMENT_POLICY_FAILURE` | 不满足背书策略 |
| `MVCC_READ_CONFLICT` | 读取的键已被其他交易修改 |
| `PHANTOM_READ_CONFLICT` | 范围查询的结果已变化 |
| `DUPLICATE_TXID` | 交易 ID 重复 |
| `BAD_CREATOR_SIGNATURE` | 创建者的签名或证书无效 |
| `INVALID_CHAINCODE` | 找不到链码定义，或链码信息不一致 |

### 与早期版本的差异

* **v2.5：** 提交流程基本相同，只有一种接收客户端。示例配置中，Peer 会通过 Gossip 向本组织的其他节点转发区块。
* **v1.4：** 使用旧的交易验证器，没有提交通知。提交哈希从 v1.4.2 开始提供。

v1.4 的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/peer_commit.md)。
