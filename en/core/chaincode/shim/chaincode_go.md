#### chaincode.go

> Source version: Fabric 1.4 and earlier

Implements the ChaincodeStub structure, which provides methods such as GetState, PutState, and DelState for user chaincode to call.

```go
type ChaincodeStub struct {
	TxID                       string
	ChannelId                  string
	chaincodeEvent             *pb.ChaincodeEvent
	args                       [][]byte
	handler                    *Handler
	signedProposal             *pb.SignedProposal
	proposal                   *pb.Proposal
	validationParameterMetakey string

	// Additional fields extracted from the signedProposal
	creator   []byte
	transient map[string][]byte
	binding   []byte

	decorations map[string][]byte
}
```

Methods that access the ledger or call other chaincodes go through the local Handler, which wraps the request in a ChaincodeMessage, sends it to the peer, and waits for the response. Methods such as GetArgs, GetTxID, and SetEvent only read or write local data and do not contact the peer.
