#### expiration.go

> Source version: Fabric 1.4 and earlier

This filter checks whether the identity (certificate) of a message's signer has expired.

```go
type expirationRejectRule struct {
    filterSupport resources
}
```

#### Apply

Extracts the signer's identity from the message envelope and returns an error if the certificate has expired. The check runs only if the channel's orderer capabilities support ExpirationCheck.
