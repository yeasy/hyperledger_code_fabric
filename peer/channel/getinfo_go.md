### getinfo.go

> 源码版本：Fabric 1.4 及更早版本

`peer channel getinfo` 命令的入口。

处理函数 `getinfo()` 先调用 InitCmdFactory 进行初始化，再调用 `getBlockChainInfo()` 获取信息，流程如下。

* 构造 ChaincodeInvocationSpec 结构，调用系统链码 qscc 的 GetChainInfo 方法，参数为通道 ID；
* 调用 `CreateProposalFromCIS()` 创建提案，并签名；
* 调用 `EndorserClient.ProcessProposal()` 发送给 Peer；
* 从应答中解码出 BlockchainInfo 结构，以 JSON 格式输出。
