## chaincode

> Source version: Fabric 1.4 and earlier

This package manages chaincode on the peer side. It builds images, starts containers, and executes chaincode.

The root directory contains the peer-side code. Its key structures include:

* ChaincodeSupport manages the chaincode runtime environment. It starts and stops containers, waits for registration, and executes chaincode.
* Handler processes messages from a chaincode. After a chaincode starts, it connects to the peer and sends a registration message. The peer creates a Handler for that connection, which processes incoming messages in a loop. The Handler records the connection state in its state field, which moves from created to established to ready.

The shim package is the library that chaincode uses. It provides the layer between chaincode and the peer.

* ChaincodeStub provides methods to read and write ledger state, get transaction information, call other chaincodes, and so on.
* Handler processes messages on the chaincode side. It also records the connection state in a state field.

The platforms package supports the different chaincode languages, which are golang, node, java, and car. It checks and packages source code, generates Dockerfiles, and so on.

The peer and the chaincode container exchange messages over one gRPC stream, as shown below. In the registration phase, note how the state changes on both sides. In the execution phase, note the request and reply for each ledger access.

![Messages between the peer and a chaincode container: register, execute, keep alive](../_images/chaincode_msg.svg)
