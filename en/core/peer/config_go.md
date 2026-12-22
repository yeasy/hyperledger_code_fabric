### config.go

> Source version: Fabric 1.4 and earlier

Provides configuration methods.

Some configuration options require computation and validation. These methods can cache the results.

The configuration variables include:

```go
var localAddress string
var localAddressError error
var peerEndpoint *pb.PeerEndpoint
var peerEndpointError error

// Cached values of commonly used configuration constants.
var syncStateSnapshotChannelSize int
var syncStateDeltasChannelSize int
var syncBlocksChannelSize int
var validatorEnabled bool
```

#### CacheConfiguration

Defines two local functions, `getLocalAddress` and `getPeerEndpoint`, then calls them to obtain the peer's configured IP address and `peerEndpoint`.

#### GetServerConfig

Builds and returns the TLS configuration for the peer's gRPC server.

#### GetClientCertificate

Returns the TLS certificate configuration for the user's gRPC client.
