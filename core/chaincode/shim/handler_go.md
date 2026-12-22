#### handler.go

> 源码版本：Fabric 1.4 及更早版本

实现链码侧的 Handler 结构，负责与 Peer 通信：把 ChaincodeStub 的请求发送给 Peer，并处理 Peer 发来的消息。

```go
type Handler struct {
	//need lock to protect chaincode from attempting
	//concurrent requests to the peer
	sync.Mutex

	//shim to peer grpc serializer. User only in serialSend
	serialLock sync.Mutex

	To         string
	ChatStream PeerChaincodeStream
	cc         Chaincode
	state      state
	// Multiple queries (and one transaction) with different txids can be executing in parallel for this chaincode
	// responseChannel is the channel on which responses are communicated by the shim to the chaincodeStub.
	responseChannel map[string]chan pb.ChaincodeMessage
}
```

成员主要包括：

* ChatStream：与 Peer 通信的 gRPC 流。
* cc：用户实现的链码。
* state：当前状态，为 created、established 或 ready。
* responseChannel：保存 Go channel 的字典，键由通道 ID 和交易 ID 拼接而成，用于把 Peer 的应答交给等待的 ChaincodeStub 方法。

##### 状态变化

1.4.12 中的 Handler 不再使用 FSM，改用 state 字段记录 created、established、ready 三个状态。下图上方是状态变化，下方是 ready 状态下一笔交易的处理过程，按编号阅读。

![链码侧 Handler 的状态变化，以及 ready 状态下接收循环、交易协程与 responseChannel 的配合](../../_images/chaincode_shim_Handler_FSM.svg)

链码启动后先发送 REGISTER 消息，然后循环接收 Peer 的消息，由 `handleMessage()` 处理。收到 KEEPALIVE 消息时原样发回，其他消息根据当前状态处理：

* created：收到 REGISTERED 后，进入 established 状态。
* established：收到 READY 后，进入 ready 状态。
* ready：可以处理以下消息。
    * RESPONSE、ERROR：放入 responseChannel 中对应的 channel。
    * INIT：调用 `handleInit()`，启动协程执行用户链码的 `Init()` 方法。
    * TRANSACTION：调用 `handleTransaction()`，启动协程执行用户链码的 `Invoke()` 方法。

`handleInit()` 和 `handleTransaction()` 都从消息的 Payload 中解析出 ChaincodeInput 结构，创建并初始化 ChaincodeStub，再调用用户链码。执行后，将结果封装为 COMPLETED 消息发给 Peer。如果 `Init()` 返回的状态码不小于 500，则发送 ERROR 消息；`Invoke()` 的错误状态仍放在 COMPLETED 消息中，由 Peer 处理。

收到不符合当前状态的消息时，Handler 向 Peer 发送 ERROR 消息，并结束消息循环。
