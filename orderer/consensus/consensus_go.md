### consensus.go

> 源码版本：Fabric 1.4 及更早版本

定义共识模块的接口 Consenter。

```go
type Consenter interface {
	HandleChain(support ConsenterSupport, metadata *cb.Metadata) (Chain, error)
}
```

HandleChain 为指定通道创建并返回一个链（Chain）对象，如 `orderer/consensus/kafka` 包中的 chainImpl 结构。
