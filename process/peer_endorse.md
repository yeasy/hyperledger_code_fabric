## Peer 提案背书过程

> 源码版本：Fabric v3.1.5

客户端把签名后的交易提案（Transaction Proposal）发给背书节点。背书节点模拟执行提案，对结果签名，再返回给客户端。**背书不会修改账本**，交易经过排序并通过验证后，世界状态才会更新。

背书的入口是 `core/endorser/endorser.go#Endorser.ProcessProposal()`，整体过程如下图所示。

![Peer 提案背书过程](_images/endorser_ProcessProposal.svg)

### 接收请求

Peer 启动时，`internal/peer/node/start.go` 用 `core/handlers/auth/auth.go#ChainFilters()` 把认证过滤器和 `Endorser` 依次串联，再注册为 gRPC 服务。请求通过全部过滤器后，才会到达 `Endorser`。

示例配置 `core.yaml` 启用了三个过滤器：

* `DefaultAuth`：直接转发请求，不做检查；
* `ExpirationCheck`：拒绝证书已过期的客户端；
* `TimeWindowCheck`：拒绝时间戳与节点时间相差过大的提案，允许的偏差由 `peer.authentication.timewindow` 指定，示例值为 15 分钟。

### 检查提案

`ProcessProposal()` 先调用 `core/endorser/msgvalidation.go#UnpackProposal()`，逐层解析提案，取出通道头、签名头、链码名称和调用参数，并计算提案哈希。临时数据（transient data）不会写入交易，因此不参与哈希计算。

提案指定了通道时，节点使用该通道的 MSP 验证身份；没有指定通道时，使用本地 MSP。

随后，`core/endorser/endorser.go#Endorser.preProcess()` 完成以下检查：

* 调用 `core/endorser/msgvalidation.go#UnpackedProposal.Validate()` 检查提案本身：
    * 通道头类型为 `ENDORSER_TRANSACTION` 或 `CONFIG`，epoch 为 0；
    * nonce 和创建者（creator）不为空；
    * 交易 ID 等于 SHA256(nonce + creator)；
    * 创建者的证书有效，对提案的签名正确。
* 提案指定了通道时，继续检查：
    * 交易 ID 在账本中不存在，防止重复提交；
    * 调用用户链码时，创建者满足 `peer/Propose` 资源的访问控制策略，默认要求具有通道的写权限。系统链码的权限在别处检查。

### 模拟执行

通过检查后，`core/endorser/endorser.go#Endorser.ProcessProposalSuccessfullyOrError()` 负责模拟执行和签名。

#### 获取交易模拟器

提案指定了通道时，节点获取交易模拟器（TxSimulator）和历史查询器（HistoryQueryExecutor）。链码对状态的读写都经过交易模拟器，写入的内容只记录在读写集中。

创建模拟器时，`core/ledger/kvledger/txmgmt/txmgr/lockbased_txmgr.go#LockBasedTxMgr.NewTxSimulator()` 会获取 `commitRWLock` 的读锁。提交区块时，更新状态数据库需要同一把锁的写锁。因此，**模拟执行的时间过长，会推迟区块提交**。

系统链码 `qscc` 和 `cscc` 不使用模拟器，以免造成死锁。

#### 查询链码定义

`core/chaincode/lifecycle/endorsement_info.go#ChaincodeEndorsementInfoSource.ChaincodeEndorsementInfo()` 返回背书所需的链码信息，包括版本、链码包 ID、背书插件，以及是否必须先初始化。

通道启用 `V2_0` 或更高的应用能力后，节点优先查询新生命周期 `_lifecycle` 中的定义，并确认：

* 本地缓存的定义序号与账本一致；
* 本组织已批准该定义；
* 本节点已安装对应的链码包。

`_lifecycle` 中没有该链码的定义，或者通道没有启用上述能力时，代码仍会查找旧生命周期 `lscc` 留下的定义。旧生命周期从 v3.0 起已移除，升级前应改用 `_lifecycle` 重新部署链码。

#### 运行链码

`core/endorser/endorser.go#Endorser.simulateProposal()` 经 `callChaincode()` 调用 `core/endorser/support.go#SupportImpl.Execute()`。后者先用装饰器处理链码输入，再交给 `core/chaincode/chaincode_support.go#ChaincodeSupport.Execute()` 执行：

1. `CheckInvocation()` 确定要运行的链码包。链码定义要求初始化时，还会检查当前版本是否已经初始化。
2. `Launch()` 确保链码可用。链码尚未运行时，`core/chaincode/runtime_launcher.go#RuntimeLauncher.Launch()` 会先构建链码。链码作为外部服务运行时，由节点主动连接；其他情况下，节点启动链码，等待它注册。
3. `core/chaincode/handler.go#Handler.Execute()` 把交易发给链码，等待结果。执行期间，链码通过同一个 gRPC 流读写状态。等待时间由 `chaincode.executetimeout` 限定，示例值为 30 秒。

#### 收集结果

链码执行完成后，`simulateProposal()` 从模拟器取出结果。

如果交易写入了私有数据，节点先释放模拟器，再通过 `gossip/service/gossip_service.go#GossipService.DistributePrivateData()` 把私有数据发给集合策略允许的节点，并存入本地的临时存储（transient store）。这一步失败时，节点不会背书。公开的读写集只包含私有数据的哈希。

最后，`buildChaincodeInterest()` 汇总交易涉及的链码、私有数据集合和键级背书策略，写入响应的 `Interest` 字段。Gateway 根据该字段确定还需要哪些组织背书。

### 签名

节点把提案哈希、链码响应、读写集、链码事件和链码版本组成提案响应载荷（ProposalResponsePayload），再调用 `core/endorser/plugin_endorser.go#PluginEndorser.EndorseWithPlugin()` 签名。

背书插件由链码定义指定，默认为 `escc`，对应 `core/handlers/endorsement/builtin/default_endorsement.go#DefaultEndorsement.Endorse()`。它把响应载荷与背书节点的身份拼接后签名。

各背书节点的响应载荷必须一致，客户端才能用它们组装交易。因此，链码的执行结果应当是确定的。

### 返回结果

**gRPC 调用成功，不代表背书成功。** 客户端还应检查响应中的状态码和背书签名。

| 情况 | gRPC 错误 | 提案响应 |
|---|---|---|
| 被过滤器拒绝，提案解析或检查失败 | 有 | 无 |
| 通道不存在，模拟执行或签名出错 | 无 | 状态码 500 和错误信息 |
| 链码返回的状态码不低于 500 | 无 | 链码响应和响应载荷，没有背书签名 |
| 链码返回的状态码为 400 至 499 | 无 | 只有链码响应，没有背书签名 |
| 未指定通道，链码返回的状态码低于 500 | 无 | 只有链码响应，没有背书签名 |
| 指定了通道，链码返回的状态码低于 400 | 无 | 链码响应、响应载荷和背书签名 |

### 与早期版本的差异

* **v2.5：** 以 v2.5.17 为例，背书主流程与 v3.1.5 相同，但没有 `TimeWindowCheck` 过滤器，未启用 `V2_0` 或更高应用能力的通道仍可通过 `lscc` 部署链码。
* **v1.4：**
    * 链码定义只来自 `lscc`，没有 `_lifecycle`；
    * 检查提案时，会拒绝不允许外部调用的系统链码；
    * 模拟执行前，会比对用户链码的实例化策略；
    * 响应中没有 `Interest` 字段。

v1.4 的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/peer_endorse.md)。
