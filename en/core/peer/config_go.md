### config.go

> Source version: Fabric 1.4 and earlier

Reads peer configuration. The peer address has to be detected and computed, so the result is cached in these variables:

```go
// Is the configuration cached?
var configurationCached = false

// Cached values and error values of the computed constants getLocalAddress(),
// getValidatorStreamAddress(), and getPeerEndpoint()
var localAddress string
var localAddressError error
var peerEndpoint *pb.PeerEndpoint
var peerEndpointError error
```

#### CacheConfiguration

Computes and caches the peer's address (localAddress) and endpoint information (peerEndpoint). `GetLocalAddress()` and `GetPeerEndpoint()` return them.

The address comes from `peer.address`, which must be in `host:port` format. If the host is `0.0.0.0` or `::`, or if `peer.addressAutoDetect` is true, the automatically detected local IP is used instead.

#### GetServerConfig

Builds and returns the peer's gRPC server configuration, including the connection timeout, TLS certificates, and keepalive parameters.

#### GetClientCertificate

Returns the TLS certificate that the peer uses when it connects to other nodes as a gRPC client. If no client certificate is configured, the server certificate is used.
