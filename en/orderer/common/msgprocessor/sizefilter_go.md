#### sizefilter.go

> Source version: Fabric 1.4 and earlier

Implements the message size filter.

```go
// Support defines the subset of the channel support required to create this filter
type Support interface {
	BatchSize() *ab.BatchSize
}

// MaxBytesRule implements the Rule interface.
type MaxBytesRule struct {
	support Support
}
```

NewSizeFilter creates a filter that rejects messages exceeding the maximum size.

Apply retrieves the configured maximum message size, compares it with the size of the incoming message, and returns an error if the message exceeds the limit.
