### consensus.go

> Source version: Fabric 1.4 and earlier

Defines the Consenter interface.

```golang
type Consenter interface {
	HandleChain(support ConsenterSupport, metadata *cb.Metadata) (Chain, error)
}
```

Initializes a static chain structure, such as ordererconsensus.kafka.chainImpl.
