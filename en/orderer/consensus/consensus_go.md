### consensus.go

> Source version: Fabric 1.4 and earlier

Defines the Consenter interface for consensus modules.

```go
type Consenter interface {
	HandleChain(support ConsenterSupport, metadata *cb.Metadata) (Chain, error)
}
```

HandleChain creates and returns a Chain object for the specified channel, such as the chainImpl struct in the `orderer/consensus/kafka` package.
