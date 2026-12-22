#### chaincode.go

> Source version: Fabric 1.4 and earlier

This file defines the ChaincodeStub struct, which provides ledger operations such as GetState, PutState, and DelState. Users can call these methods directly from chaincode.

```go
type ChaincodeStub struct {
	TxID           string
	chaincodeEvent *pb.ChaincodeEvent
	args           [][]byte
	handler        *Handler
	signedProposal *pb.SignedProposal
	proposal       *pb.Proposal

	// Additional fields extracted from the signedProposal
	creator   []byte
	transient map[string][]byte
	binding   []byte
}
```

The stub in turn calls methods on the local Handler. In most cases, these methods wrap the request in a ChaincodeMessage and send it to the peer to perform the specified operation.
