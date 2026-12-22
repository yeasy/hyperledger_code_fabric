#### ccintf.go

> Source version: Fabric 1.4 and earlier

The main definitions are:

* ChaincodeStream is the message stream between chaincode and the peer, with the methods Send and Recv. Chaincode in a Docker container uses a gRPC stream, and system chaincode inside the peer process uses Go channels.
* CCSupport is the interface that handles the message stream. ChaincodeSupport implements it.
* CCID identifies a chaincode. It is used to generate container names, among other things.

```go
//CCID encapsulates chaincode ID
type CCID struct {
	Name    string
	Version string
}
```
