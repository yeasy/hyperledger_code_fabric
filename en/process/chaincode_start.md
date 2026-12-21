## Chaincode Startup

> Source version: Fabric 1.4 and earlier, update pending

### Introduction

This section covers user chaincode (UCC), a key component for application developers. It implements the logic for managing state in a distributed blockchain ledger. Developers can use it to build a wide range of complex applications.

In Hyperledger Fabric, chaincode runs in a Docker container by default. The peer calls the Docker API to create and start the chaincode container. Once running, the container establishes a gRPC connection to the peer. The two communicate by exchanging ChaincodeMessage messages. The chaincode container uses interfaces from the core.chaincode.shim package to send requests to the peer.

### Typical Structure

The following example shows the typical structure of chaincode. Developers need only implement Init() and Invoke(), using shim.ChaincodeStubInterface to interact with the ledger.

```go
package main

import (
	"errors"
	"fmt"
	"github.com/hyperledger/fabric/core/chaincode/shim"
)

type DemoChaincode struct { }

func (t *DemoChaincode) Init(stub shim.ChaincodeStubInterface) pb.Response {
	// more logics using stub here
	return stub.Success(nil)
}

func (t *DemoChaincode) Invoke(stub shim.ChaincodeStubInterface) pb.Response
	// more logics using stub here
	return stub.Success(nil)
}

func main() {
	err := shim.Start(new(DemoChaincode))
	if err != nil {
		fmt.Printf("Error starting DemoChaincode: %s", err)
	}
}
```

### Startup Process

Chaincode is an ordinary Go program whose main function calls Start() in the shim layer. The following diagram shows the startup process.

![Chaincode startup process](_images/chaincode_Start.png)

Initialization comes first. It includes reading the default configuration and establishing a gRPC connection to the peer. The two main methods involved are `NewChaincodeSupportClient(cc *grpc.ClientConn)` and `chaincodeSupportClient.Register(ctx context.Context, opts ...grpc.CallOption)`.

After initialization, the chaincode creates a finite state machine (FSM, github.com/looplab/fsm). Based on the incoming message and the current state, the FSM triggers a state transition and executes predefined actions.

*The peer also uses a similar FSM to manage responses to messages.*

The chaincode then sends its first gRPC message, ChaincodeMessage_REGISTER, over the established connection to register with the peer. Once registration succeeds, the chaincode enters a message processing loop. It waits for messages from the peer and for its own state transition messages (nextState).

The chaincode and peer then use their FSMs to handle messages as follows.

* The peer receives ChaincodeMessage_REGISTER from the chaincode container, registers the chaincode with a local Handler, and sends ChaincodeMessage_REGISTERED back to the container. The peer then changes its state to established, sends ChaincodeMessage_READY to the chaincode, and changes its state to ready.
* When the chaincode receives ChaincodeMessage_REGISTERED, registration is complete. It changes its state to established and takes no other action. When it receives ChaincodeMessage_READY, it changes its state to ready.
* The peer sends ChaincodeMessage_INIT to the chaincode container to trigger chaincode initialization.
* The chaincode container receives ChaincodeMessage_INIT and calls Handler.handleInit() to initialize the chaincode. This primarily involves initializing the required ChaincodeStub and calling the chaincode's Init() method. Once initialization succeeds, the container sends ChaincodeMessage_COMPLETED back to the peer. The chaincode container is now ready to handle calls to Invoke().
* When the chaincode is invoked, the peer sends it ChaincodeMessage_TRANSACTION.
* When the chaincode receives ChaincodeMessage_TRANSACTION, it calls Invoke(). Depending on the user-defined logic in Invoke(), the chaincode may send the peer messages such as ChaincodeMessage_GET_HISTORY_FOR_KEY, ChaincodeMessage_GET_QUERY_RESULT, ChaincodeMessage_GET_STATE, ChaincodeMessage_GET_STATE_BY_RANGE, ChaincodeMessage_QUERY_STATE_CLOSE, ChaincodeMessage_QUERY_STATE_NEXT, and ChaincodeMessage_INVOKE_CHAINCODE. The peer processes each message and replies with ChaincodeMessage_RESPONSE. Finally, the chaincode sends ChaincodeMessage_COMPLETE to the peer to indicate that the invocation is complete.
* Throughout this process, the peer and chaincode periodically exchange ChaincodeMessage_KEEPALIVE messages to confirm that both are still online.
