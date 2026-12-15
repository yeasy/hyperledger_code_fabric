### consensus.go
Defines the Consenter interface.

```golang
type Consenter interface {
	HandleChain(support ConsenterSupport, metadata *cb.Metadata) (Chain, error)
}
```

Initializes a static chain structure, such as ordererconsensus.kafka.chainImpl.
