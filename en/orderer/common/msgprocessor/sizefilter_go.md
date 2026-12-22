#### sizefilter.go

> Source version: Fabric 1.4 and earlier

Implements the message size filter.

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

NewSizeFilter creates a message size filter.

Apply compares the message size with `BatchSize.AbsoluteMaxBytes` in the channel configuration and returns an error if the message exceeds the limit.
