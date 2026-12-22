#### bootstrap.go

> Source version: Fabric 1.4 and earlier

```go
type Helper interface {
	// GenesisBlock should return the genesis block required to bootstrap
	// the ledger (be it reading from the filesystem, generating it, etc.)
	GenesisBlock() *ab.Block
}
```

The Helper interface defines a single method, GenesisBlock. It returns the genesis block needed to bootstrap the ledger, usually by reading it from a file.

The file also defines the Replacer interface, which replaces the genesis block file during a consensus-type migration.
