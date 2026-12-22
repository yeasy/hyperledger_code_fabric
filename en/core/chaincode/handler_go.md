### handler.go

> Source version: Fabric 1.4 and earlier

Implements the peer-side Handler structure, which processes messages from a chaincode.

#### The Handler Structure

The peer keeps one Handler for each chaincode connection. The main fields are shown below. Dependencies used for access checks, ledger access, and so on are left out.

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

After a chaincode starts, it calls the peer's `Register()` method over gRPC. That method calls `HandleChaincodeStream()`, which creates a Handler and enters the message loop in `ProcessStream()`.

#### The ProcessStream() Main Message Loop

The method receives messages from the chaincode stream in a separate goroutine and processes them one by one in the main loop. The loop is shown below, without logging and the handling of receive errors.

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

The select statement waits for three kinds of events.

* `msgAvail`: a message has arrived from the chaincode. The loop passes it to `handleMessage()` and then receives the next one.
* `h.errChan`: an asynchronous send has failed, so the loop ends.
* `keepaliveCh`: it is time to send a keepalive message. This happens only if `chaincode.keepalive` is set. The sample configuration uses 0, which means that none are sent.

#### Processing Messages in handleMessage()

Earlier versions processed messages with a finite state machine (FSM). 1.4.12 uses the state field and a switch statement instead. KEEPALIVE messages are ignored. Other messages are handled according to the current state.

* created: only REGISTER is accepted. `HandleRegister()` records the chaincode in the HandlerRegistry, replies with REGISTERED, and moves to established. It then sends READY and moves to ready.
* ready: a COMPLETED or ERROR message means that the chaincode has finished executing, so the handler notifies the `Execute()` call that is waiting for the result. For requests such as GET\_STATE, PUT\_STATE, and INVOKE\_CHAINCODE, it starts a goroutine in which `HandleTransaction()` checks the transaction context, calls the matching HandleXXX method, and sends a RESPONSE or ERROR message back to the chaincode.

A message that is not allowed in the current state makes the message loop return an error, which closes the connection.

#### Executing Chaincode with Execute()

Creates a context for the transaction, sends an INIT or TRANSACTION message to the chaincode, and waits for the result. It returns an error if execution times out or the connection ends.
