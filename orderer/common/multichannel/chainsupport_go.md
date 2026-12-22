#### chainsupport.go

> 源码版本：Fabric 1.4 及更早版本

ChainSupport 结构汇集单个通道的各类资源，包括账本、消息处理器、区块写入器、共识模块和区块切割器。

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
