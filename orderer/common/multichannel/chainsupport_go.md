#### chainsupport.go

> 源码版本：Fabric 1.4 及更早版本

ChainSupport 结构是单个通道的管理句柄。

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
