#### expiration.go

> Source version: Fabric 1.4 and earlier

This filter checks whether a message has expired.

```go
type expirationRejectRule struct {
    filterSupport resources
}
```

#### Apply

Extracts the identity from the message envelope and checks whether it has expired.
