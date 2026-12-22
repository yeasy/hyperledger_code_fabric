### handler.go

> 源码版本：Fabric 1.4 及更早版本

实现 Peer 侧的 Handler 结构，处理链码发来的消息。

#### Handler 结构体

Peer 为每个链码连接维护一个 Handler。主要字段如下（省略了用于检查权限、访问账本等的依赖接口）。

```go
type Handler struct {
	// Keepalive specifies the interval at which keep-alive messages are sent.
	Keepalive time.Duration
	// Registry is used to track active handlers.
	Registry Registry
	// TXContexts is a collection of TransactionContext instances
	// that are accessed by channel name and transaction ID.
	TXContexts ContextRegistry
	// ...

	// state holds the current handler state. It will be created, established, or
	// ready.
	state State
	// chaincodeID holds the ID of the chaincode that registered with the peer.
	chaincodeID *pb.ChaincodeID
	// serialLock is used to serialize sends across the grpc chat stream.
	serialLock sync.Mutex
	// chatStream is the bidirectional grpc stream used to communicate with the
	// chaincode instance.
	chatStream ccintf.ChaincodeStream
	// errChan is used to communicate errors from the async send to the receive loop
	errChan chan error
	// ...
}
```

链码启动后，通过 gRPC 调用 Peer 的 `Register()` 方法，进一步调用 `HandleChaincodeStream()`，创建 Handler 并进入 `ProcessStream()` 消息循环。

#### ProcessStream() 主消息循环

该方法在单独的协程中从链码的消息流接收消息，在主循环中依次处理。主循环代码如下（省略了日志和接收错误的处理）：

```go
	for {
		select {
		case rmsg := <-msgAvail:
			switch {
			// ... return on EOF, receive error, or nil message
			default:
				err := h.handleMessage(rmsg.msg)
				if err != nil {
					err = errors.WithMessage(err, "error handling message, ending stream")
					return err
				}

				go receiveMessage()
			}

		case sendErr := <-h.errChan:
			err := errors.Wrapf(sendErr, "received error while sending message, ending chaincode support stream")
			return err
		case <-keepaliveCh:
			h.serialSendAsync(&pb.ChaincodeMessage{Type: pb.ChaincodeMessage_KEEPALIVE})
			continue
		}
	}
```

select 语句等待三类事件：

* `msgAvail`：收到链码的消息，交给 `handleMessage()` 处理，然后继续接收下一条。
* `h.errChan`：异步发送消息失败，结束循环。
* `keepaliveCh`：定期发送心跳消息。只有配置了 `chaincode.keepalive` 才会触发，示例配置为 0，即不发送。

#### handleMessage() 处理消息

早期版本用有限状态机（FSM）处理消息，1.4.12 改用 state 字段和 switch 语句。收到的 KEEPALIVE 消息直接忽略，其他消息根据当前状态处理：

* created：只接受 REGISTER 消息。`HandleRegister()` 在 HandlerRegistry 中登记该链码，回复 REGISTERED 后进入 established 状态，再发送 READY 并进入 ready 状态。
* ready：收到 COMPLETED 或 ERROR 消息，说明链码执行结束，通知正在等待结果的 `Execute()` 方法。收到 GET\_STATE、PUT\_STATE、INVOKE\_CHAINCODE 等请求，则启动协程，由 `HandleTransaction()` 检查交易上下文并调用对应的 HandleXXX 方法，再把 RESPONSE 或 ERROR 消息发回链码。

不符合当前状态的消息会使消息循环返回错误，连接随之关闭。

#### Execute() 执行链码

为交易创建上下文，向链码发送 INIT 或 TRANSACTION 消息，然后等待执行结果。执行超时或连接断开时返回错误。
