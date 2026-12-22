#### handler.go

> Source version: Fabric 1.4 and earlier

This file primarily implements the Handler struct. Its handleXXX methods implement the ledger operations defined in the Chaincode interface.

```go
type Handler struct {
	sync.RWMutex
	//shim to peer grpc serializer. User only in serialSend
	serialLock sync.Mutex
	To         string
	ChatStream PeerChaincodeStream
	FSM        *fsm.FSM
	cc         Chaincode
	// Multiple queries (and one transaction) with different txids can be executing in parallel for this chaincode
	// responseChannel is the channel on which responses are communicated by the shim to the chaincodeStub.
	responseChannel map[string]chan pb.ChaincodeMessage
	nextState       chan *nextStateInfo
}
```

The main fields are:

* ChatStream is the gRPC stream used to communicate with the peer.
* FSM is the primary state machine for event handling. It calls different methods depending on the event it receives.
* cc is the chaincode the handler serves.
* responseChannel is a map of local Go channels keyed by TxID. Each channel can hold messages for the caller to use later.
* nextState is a local Go channel that can hold the next operation and its associated data.

##### FSM

![](../../_images/chaincode_shim_Handler_FSM.png)

The newChaincodeHandler() method initializes the FSM.

The FSM can trigger the following methods. Each first attempts to extract a ChaincodeMessage from e.Args[0]. If the attempt fails, the method returns. Otherwise, it continues.

* beforeRegistered(e) receives confirmation that registration with the peer succeeded. It takes no further action.
* afterResponse(e) places the message in responseChannel.
* afterError(e) places the message in responseChannel.
* beforeInit(e) receives an INIT message requesting initialization. After parsing the message, it calls Handler.handleInit(). This method parses the message's Payload into a ChaincodeInput struct, uses that information to create a stub, and calls stub.init to initialize fields such as TxID, args, handler, signedProposal, creator, transient, and binding. It then calls the user-written Init method on the Handler's chaincode instance. It wraps the result in a COMPLETED ChaincodeMessage and queues it in nextState for transmission.
* beforeTransaction(e) receives a TRANSACTION message requesting a transaction. After parsing the message, it calls Handler.handleTransaction(). This method parses the message's Payload into a ChaincodeInput struct, uses that information to create a stub, and calls stub.init to initialize fields such as TxID, args, handler, signedProposal, creator, transient, and binding. It then calls the user-written Invoke method on the Handler's chaincode instance. It wraps the result in a COMPLETED ChaincodeMessage and queues it in nextState for transmission.
