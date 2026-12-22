### connection.go

> Source version: Fabric 1.4 and earlier

This file provides functions for managing gRPC connections.

```go
func NewClientConnectionWithAddress(peerAddress string, block bool, tslEnabled bool, creds credentials.TransportAuthenticator) (*grpc.ClientConn, error)
```

Establishes a gRPC channel to the specified address.

```go
func InitTLSForPeer() credentials.TransportAuthenticator
```

Returns the peer's TLS client credentials, generated from the file specified by peer.tls.cert.file.
