#### chainsupport.go

> Source version: Fabric 1.4 and earlier

The ChainSupport struct provides a handle for managing a single channel.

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
