## chaincode

> 源码版本：Fabric 1.4 及更早版本

负责 Peer 侧的链码（chaincode）管理，包括构建镜像、启动容器和执行链码。

根目录下是 Peer 侧代码，比较核心的结构包括：

* ChaincodeSupport：管理链码的运行环境，包括启动和停止容器、等待注册、执行链码等。
* Handler：链码启动后会连接 Peer 并发送注册消息，Peer 为该连接创建一个 Handler，循环处理链码发来的消息。Handler 用 state 字段记录连接状态，依次为 created、established 和 ready。

shim 包是链码使用的库，提供链码与 Peer 交互的中间层。

* ChaincodeStub：提供读写账本状态、获取交易信息、调用其他链码等方法。
* Handler：链码一侧的消息处理，同样用 state 字段记录连接状态。

platforms 包支持不同的链码语言，包括 golang、node、java 和 car，负责检查和打包源码、生成 Dockerfile 等。

Peer 与链码容器通过一条 gRPC 流交换消息，如下图所示。注册阶段要看两侧状态的变化，执行阶段要看链码每次访问账本时的请求和应答。

![Peer 与链码容器之间的消息：注册、执行、保活](../_images/chaincode_msg.svg)
