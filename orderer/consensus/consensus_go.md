### consensus.go

> 源码版本：Fabric 1.4 及更早版本

共识器的接口。

```golang
type Consenter interface {
	HandleChain(support ConsenterSupport, metadata *cb.Metadata) (Chain, error)
}
```

初始化一个静态的链结构，如 ordererconsensus.kafka.chainImpl 结构。