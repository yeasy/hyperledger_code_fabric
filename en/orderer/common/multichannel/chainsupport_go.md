#### chainsupport.go

> Source version: Fabric 1.4 and earlier

The ChainSupport struct brings together the resources of a single channel, including its ledger, message processor, block writer, consensus module, and block cutter.

```go
// ChainSupport holds the resources for a particular channel.
type ChainSupport struct {
	*ledgerResources
	msgprocessor.Processor
	*BlockWriter
	consensus.Chain
	cutter blockcutter.Receiver
	crypto.LocalSigner
}
```
