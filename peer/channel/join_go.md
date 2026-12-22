### join.go

> 源码版本：Fabric 1.4 及更早版本

`peer channel join` 命令的入口。客户端只负责构造和发送提案，加入通道的工作由 Peer 完成。

签名提案的结构如下图所示，浅蓝色字段是加入通道特有的内容。

![加入通道时的 SignedProposal 结构](../_images/signed_proposal.svg)

* 客户端读取 `-b` 指定的创世区块文件，创建 ChaincodeSpec（CS）结构。其 Input.Args 的第一个参数是 cscc.JoinChain，第二个参数是创世区块。
* 用 CS 构造 ChaincodeInvocationSpec（CIS）结构。
* 用 CIS 创建提案（Proposal）并签名，通道头部类型为 CONFIG。
* 客户端通过 gRPC 调用 Peer 的 `ProcessProposal()` 方法，由系统链码 cscc 处理。cscc 检查创世区块，并要求提案签名者是本地 MSP 的管理员，然后用创世区块创建本地账本和通道资源，再初始化该通道上的系统链码。
* 创建通道资源时，Peer 从通道配置中读取 orderer 地址，并启动该通道的 gossip 服务，之后即可从 orderer 或其他 Peer 获取区块。
