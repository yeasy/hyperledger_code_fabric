#### expiration.go

This filter checks whether a message has expired.

```
type expirationRejectRule struct {
    filterSupport resources
}
```

#### Apply

Extracts the identity from the message envelope and checks whether it has expired.
