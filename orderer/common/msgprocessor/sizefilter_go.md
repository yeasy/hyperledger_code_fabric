#### sizefilter.go

> 源码版本：Fabric 1.4 及更早版本

消息大小过滤器的实现。

```go
// SizeFilterResources defines the subset of the channel resources required to create this filter
type SizeFilterResources interface {
	// OrdererConfig returns the config.Orderer for the channel and whether the Orderer config exists
	OrdererConfig() (channelconfig.Orderer, bool)
}

// MaxBytesRule implements the Rule interface.
type MaxBytesRule struct {
	resources SizeFilterResources
}
```

NewSizeFilter 创建一个消息大小过滤器。

Apply 比较消息大小与通道配置中的 `BatchSize.AbsoluteMaxBytes`，超出时返回错误。
