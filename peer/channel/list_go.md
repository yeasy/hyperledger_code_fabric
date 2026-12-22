### list.go

> 源码版本：Fabric 1.4 及更早版本

`peer channel list` 命令的入口，主要实现过程如下：

* 客户端创建 ChaincodeSpec 结构，其 Input.Args 只有一个参数 cscc.GetChannels，再用它构造 ChaincodeInvocationSpec 结构。
* 创建提案（Proposal）并签名，通道头部类型为 ENDORSER\_TRANSACTION。
* 客户端通过 gRPC 调用 Peer 的 `ProcessProposal()` 方法，由系统链码 cscc 查询本地通道信息并返回。提案签名者须是本地 MSP 的成员。
* 客户端从应答中提取通道列表并输出。
