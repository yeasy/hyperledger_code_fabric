#### ccintf.go

> 源码版本：Fabric 1.4 及更早版本

比较重要的是

```go
//CCID encapsulates chaincode ID
type CCID struct {
	ChaincodeSpec *pb.ChaincodeSpec
	NetworkID     string
	PeerID        string
}
```