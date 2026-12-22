#### ccintf.go

> Source version: Fabric 1.4 and earlier

The key definition is:

```go
//CCID encapsulates chaincode ID
type CCID struct {
	ChaincodeSpec *pb.ChaincodeSpec
	NetworkID     string
	PeerID        string
}
```
