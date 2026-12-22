#### ccintf.go

> 源码版本：Fabric 1.4 及更早版本

主要包括：

* ChaincodeStream：链码与 Peer 之间的消息流，提供 Send 和 Recv 方法。Docker 容器中的链码使用 gRPC 流，进程内的系统链码使用 Go channel。
* CCSupport：处理消息流的接口，由 ChaincodeSupport 实现。
* CCID：链码标识，用于生成容器名称等。

```go
//CCID encapsulates chaincode ID
type CCID struct {
	Name    string
	Version string
}
```
