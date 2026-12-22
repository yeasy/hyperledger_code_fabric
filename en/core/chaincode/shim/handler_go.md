#### handler.go

> Source version: Fabric 1.4 and earlier

Implements the chaincode-side Handler structure, which communicates with the peer. It sends requests from ChaincodeStub to the peer and processes messages from the peer.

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

The main fields are:

* ChatStream is the gRPC stream used to communicate with the peer.
* cc is the chaincode implemented by the user.
* state is the current state: created, established, or ready.
* responseChannel is a map of Go channels. Each key is a channel ID joined with a transaction ID. It passes responses from the peer to the ChaincodeStub methods that are waiting for them.

##### State Changes

In 1.4.12 the Handler no longer uses an FSM. A state field holds one of three states: created, established, or ready. The top of the figure shows the state changes. The lower part shows how one transaction is handled in the ready state; follow the numbers.

![State changes of the shim Handler, and how the receive loop, transaction goroutine, and responseChannel work together in the ready state](../../_images/chaincode_shim_Handler_FSM.svg)

After the chaincode starts, it sends a REGISTER message and then receives messages from the peer in a loop. `handleMessage()` processes them. It sends a KEEPALIVE message straight back and handles other messages according to the current state.

* created: on REGISTERED, it moves to established.
* established: on READY, it moves to ready.
* ready: it can process the following messages.
    * RESPONSE and ERROR are put into the matching channel in responseChannel.
    * INIT calls `handleInit()`, which starts a goroutine that runs the `Init()` method of the user chaincode.
    * TRANSACTION calls `handleTransaction()`, which starts a goroutine that runs the `Invoke()` method of the user chaincode.

Both `handleInit()` and `handleTransaction()` parse a ChaincodeInput structure from the message's Payload, create and initialize a ChaincodeStub, and then call the user chaincode. They wrap the result in a COMPLETED message and send it to the peer. If `Init()` returns a status code of 500 or higher, an ERROR message is sent instead. An error status from `Invoke()` is still sent in a COMPLETED message, and the peer handles it.

If a message is not allowed in the current state, the Handler sends an ERROR message to the peer and ends the message loop.
