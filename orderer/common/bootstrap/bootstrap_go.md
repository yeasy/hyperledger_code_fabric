#### bootstrap.go

> 源码版本：Fabric 1.4 及更早版本

```go
type Helper interface {
	// GenesisBlock should return the genesis block required to bootstrap
	// the ledger (be it reading from the filesystem, generating it, etc.)
	GenesisBlock() *ab.Block
}
```

Helper 接口只有一个 GenesisBlock 方法，返回引导账本所需的创世区块，通常从文件中读取。

此外还定义了 Replacer 接口，用于在迁移共识类型时替换创世区块文件。
