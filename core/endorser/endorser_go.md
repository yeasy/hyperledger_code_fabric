### endorser.go

> 源码版本：Fabric 1.4 及更早版本

定义和实现 Endorser 结构体。`peer node start` 命令启动时，调用 `NewEndorserServer()` 创建 Endorser。

```go
// Endorser provides the Endorser service ProcessProposal
type Endorser struct {
	distributePrivateData privateDataDistributor
	s                     Support
	PlatformRegistry      *platforms.Registry
	PvtRWSetAssembler
	Metrics *EndorserMetrics
}
```

该结构体最关键的方法是 `func (e *Endorser) ProcessProposal(ctx context.Context, signedProp *pb.SignedProposal) (*pb.ProposalResponse, error)`，供客户端通过 gRPC 调用，对签名的交易提案（Signed Proposal）进行背书。

背书过程主要完成如下操作：

* 检查提案合法性；
* 模拟执行提案：在账本当前状态上执行链码，结果记录在读写集中，不修改账本；
* 对提案进行背书：对提案内容和执行结果进行签名，返回提案响应消息。

#### ProcessProposal() 方法主要过程

主要过程如下图所示，依次为检查提案、模拟执行、背书。红色处返回错误或不背书，通道为空时也不背书；最后一步按通道 ID 和响应状态决定是否签名。

![ProcessProposal() 的处理过程：检查提案、模拟执行、背书，以及各步失败时的返回](../_images/core_endorser_Endorser_ProcessProposal.svg)

* 调用 `preProcess()` 检查提案合法性。
  * 调用 `ValidateProposalMessage()` 检查签名提案，包括通道头类型是否合法、签名头是否包括 nonce 和 creator、creator 的证书是否有效、签名是否正确，以及交易 ID 是否由 nonce 和 creator 计算得出。
  * 如果调用的是系统链码（SCC），检查它是否允许从外部调用。cscc、lscc 和 qscc 都允许。
  * 如果通道 ID 不为空，检查账本中是否已有相同 ID 的交易。
  * 如果通道 ID 不为空，且调用的是用户链码，检查提案签名者是否有权提交提案，默认要求满足通道的 Writers 策略。该检查与链码的背书策略无关。
* 模拟执行提案。
  * 如果通道 ID 不为空，且调用的不是 cscc 或 qscc，从账本获取交易模拟器（TxSimulator）和历史查询器（HistoryQueryExecutor）。
  * 调用 `SimulateProposal()` 执行链码。如果返回的状态码不小于 500，返回失败的 ProposalResponse，不进行背书。
* 对执行结果进行背书。
  * 如果通道 ID 为空，不需要背书，直接返回执行结果。
  * 否则调用 `endorseProposal()`。如果返回的状态码不小于 400，响应中没有背书。
  * 将链码的执行结果写入 ProposalResponse 的 Response 字段后返回。

#### SimulateProposal 方法

主要过程如下：

* 从提案中提取 ChaincodeInvocationSpec，其中包含调用链码的参数。
* 对用户链码，从账本中读取链码定义，并检查其中的实例化策略与本地安装包中的是否一致，避免有人绕过安装包指定的实例化策略。
* 调用 `callChaincode()` 执行链码，返回响应和链码事件。
* 从交易模拟器获取读写集。如果包括私有数据，通过 gossip 分发给有权限的 Peer，响应中只包含其哈希值。
* 返回链码定义、响应、读写集和链码事件。

#### endorseProposal 方法

主要过程如下：

* 确定背书插件的名称。系统链码使用 escc，用户链码使用其链码定义中的名称，默认也是 escc。
* 调用 `EndorseWithPlugin()`（见 plugin\_endorser.go）。如果响应的状态码不小于 400，直接返回该响应，不进行背书。
* 否则用读写集、链码事件、响应等构造 ProposalResponsePayload，由插件签名，得到包含背书的 ProposalResponse。

1.4.12 中，背书逻辑由 Peer 直接调用插件完成，escc 不再是系统链码。

#### callChaincode 方法

系统链码和用户链码都通过此方法执行，主要过程如下：

* 调用 Support 的 `Execute()` 方法，由 ChaincodeSupport 把请求发送给链码执行。如果链码还没有启动，会先启动容器。
* 如果响应的状态码不小于 400，直接返回。
* 如果是实例化或升级链码（调用 lscc 的 deploy 或 upgrade 方法），再调用 `ExecuteLegacyInit()`，启动新链码并执行其 `Init()` 方法。两次调用使用同一个交易模拟器，因此结果记录在同一个读写集中。
