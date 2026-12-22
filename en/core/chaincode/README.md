## chaincode

> Source version: Fabric 1.4 and earlier

This package handles chaincode operations, including building chaincode images, invoking chaincode, and running queries.

The code has two main parts. The root directory contains the peer-side code. Its key structs include:

* ChaincodeSupport uses the vmc driver to manage chaincode containers. Its responsibilities include starting containers, handling registration, and executing contracts.
* Handler handles messages from chaincode. Once a chaincode container starts, it sends a registration message that prompts the peer to create a handler, then enters its main loop to respond to messages. The peer uses a state machine with triggers such as before and after to manage its responses to different chaincode messages.

The shim subpackage provides an intermediate layer through which chaincode interacts with the ledger.

* ChaincodeStub provides methods that chaincode uses to modify ledger state.
* Handler uses a state machine on the chaincode side to track shim events.

The platforms package supports specific chaincode platforms, including golang, java, and car. For example, it handles packaging during deployment.


![](../_images/chaincode_msg.png)
