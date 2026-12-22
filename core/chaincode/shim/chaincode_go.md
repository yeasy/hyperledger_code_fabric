#### chaincode.go

> 源码版本：Fabric 1.4 及更早版本

实现 ChaincodeStub 结构，提供 GetState、PutState、DelState 等方法，供用户链码调用。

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

访问账本或调用其他链码的方法会进一步调用本地的 Handler 结构，把请求封装为 ChaincodeMessage 发给 Peer，并等待应答。GetArgs、GetTxID、SetEvent 等方法只读写本地数据，不与 Peer 通信。
