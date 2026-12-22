### handler.go

> Source version: Fabric 1.4 and earlier

This file provides two main components:

* The Handler struct responds to messages from its associated chaincode container and contains a state machine.
* The HandleChaincodeStream\(\) function initializes a Handler and enters a loop that continuously receives messages from the chaincode container.

#### The Handler Struct

The peer maintains a Handler for each chaincode. The Handler uses an internal state machine to process messages from the associated chaincode container.

The Handler struct implements the MessageHandler interface. Its `HandleMessage(msg *pb.ChaincodeMessage) error` method serves as the entry point for processing messages.

```go
type Handler struct {
	sync.RWMutex
	//peer to shim grpc serializer. User only in serialSend
	serialLock  sync.Mutex
	ChatStream  ccintf.ChaincodeStream
	FSM         *fsm.FSM
	ChaincodeID *pb.ChaincodeID
	ccInstance  *sysccprovider.ChaincodeInstance

	chaincodeSupport *ChaincodeSupport
	registered       bool
	readyNotify      chan bool
	// Map of tx txid to either invoke tx. Each tx will be
	// added prior to execute and remove when done execute
	txCtxs map[string]*transactionContext

	txidMap map[string]bool

	// used to do Send after making sure the state transition is complete
	nextState chan *nextStateInfo
}
```

When the chaincode container starts, it calls the server's Register\(\) method. Register\(\) then calls HandleChaincodeStream\(\), which creates a Handler and enters the message reception loop.

```go
// HandleChaincodeStream Main loop for handling the associated Chaincode stream
func HandleChaincodeStream(chaincodeSupport *ChaincodeSupport, ctxt context.Context, stream ccintf.ChaincodeStream) error {
    deadline, ok := ctxt.Deadline()
    chaincodeLogger.Debugf("Current context deadline = %s, ok = %v", deadline, ok)
    handler := newChaincodeSupportHandler(chaincodeSupport, stream)
    return handler.processStream()
}
```

The newChaincodeSupportHandler function initializes the finite state machine (FSM).

The call to handler.processStream\(\) then starts the main loop that processes messages from the chaincode container.

#### The handler.processStream\(\) Main Message Loop

The peer maintains a bidirectional stream to the chaincode (CC) and processes messages in a loop. The loop runs in `func (handler *Handler) processStream() error`, which is called automatically after the chaincode registers with the peer.

The main loop is as follows:

```go
    for {
		in = nil
		err = nil
		nsInfo = nil
		if recv {
			recv = false
			go func() {
				var in2 *pb.ChaincodeMessage
				in2, err = handler.ChatStream.Recv()
				msgAvail <- in2
			}()
		}
		select {
		case sendErr := <-errc:
			if sendErr != nil {
				return sendErr
			}
			//send was successful, just continue
			continue
		case in = <-msgAvail:
			// Defer the deregistering of the this handler.
			if err == io.EOF {
				err = errors.Wrapf(err, "received EOF, ending chaincode support stream")
				chaincodeLogger.Debugf("%+v", err)
				return err
			} else if err != nil {
				chaincodeLogger.Errorf("Error handling chaincode support stream: %+v", err)
				return err
			} else if in == nil {
				err = errors.New("received nil message, ending chaincode support stream")
				chaincodeLogger.Debugf("%+v", err)
				return err
			}
			chaincodeLogger.Debugf("[%s]Received message %s from shim", shorttxid(in.Txid), in.Type.String())
			if in.Type.String() == pb.ChaincodeMessage_ERROR.String() {
				chaincodeLogger.Errorf("Got error: %s", string(in.Payload))
			}

			// we can spin off another Recv again
			recv = true

			if in.Type == pb.ChaincodeMessage_KEEPALIVE {
				chaincodeLogger.Debug("Received KEEPALIVE Response")
				// Received a keep alive message, we don't do anything with it for now
				// and it does not touch the state machine
				continue
			}
		case nsInfo = <-handler.nextState:
			in = nsInfo.msg
			if in == nil {
				err = errors.New("next state nil message, ending chaincode support stream")
				chaincodeLogger.Debugf("%+v", err)
				return err
			}
			chaincodeLogger.Debugf("[%s]Move state message %s", shorttxid(in.Txid), in.Type.String())
		case <-handler.waitForKeepaliveTimer():
			if handler.chaincodeSupport.keepalive <= 0 {
				chaincodeLogger.Errorf("Invalid select: keepalive not on (keepalive=%d)", handler.chaincodeSupport.keepalive)
				continue
			}

			//if no error message from serialSend, KEEPALIVE happy, and don't care about error
			//(maybe it'll work later)
			handler.serialSendAsync(&pb.ChaincodeMessage{Type: pb.ChaincodeMessage_KEEPALIVE}, nil)
			continue
		}

		err = handler.handleMessage(in)
		if err != nil {
			err = errors.WithMessage(err, "error handling message, ending stream")
			chaincodeLogger.Errorf("[%s] %+v", shorttxid(in.Txid), err)
			return err
		}

		if nsInfo != nil && nsInfo.sendToCC {
			chaincodeLogger.Debugf("[%s]sending state message %s", shorttxid(in.Txid), in.Type.String())
			//ready messages are sent sync
			if nsInfo.sendSync {
				if in.Type.String() != pb.ChaincodeMessage_READY.String() {
					panic(fmt.Sprintf("[%s]Sync send can only be for READY state %s\n", shorttxid(in.Txid), in.Type.String()))
				}
				if err = handler.serialSend(in); err != nil {
					return errors.WithMessage(err, fmt.Sprintf("[%s]error sending ready  message, ending stream:", shorttxid(in.Txid)))
				}
			} else {
				//if error bail in select
				handler.serialSendAsync(in, errc)
			}
		}
	}
```

The loop first uses a select statement to wait for several kinds of messages and events:

* `case in = <-msgAvail` reads a request from the chaincode.
* `case nsInfo = <-handler.nextState` reads the additional message associated with a transition to the next state.
* `case <-handler.waitForKeepaliveTimer()` sends periodic keepalive messages.

After receiving a valid message, the loop calls `handler.HandleMessage(in)` to process the chaincode message. For a state transition message, it also checks whether to send the message to the chaincode (sendToCC is True). Only READY messages, which indicate that the chaincode is running normally, can be sent synchronously.

#### FSM

The `func newChaincodeSupportHandler(chaincodeSupport *ChaincodeSupport, peerChatStream ccintf.ChaincodeStream) *Handler` function defines most of the states and events.

Simple events such as GET\_STATE and GET\_STATE\_BY\_RANGE generally invoke the corresponding handleXXX method.

The PUT\_STATE, DEL\_STATE, and INVOKE\_CHAINCODE events trigger the enterBusyState\(\) method.
