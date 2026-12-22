### config.go

> 源码版本：Fabric 1.4 及更早版本

读取与 Peer 相关的配置。Peer 地址需要经过检测和计算，结果会缓存在以下变量中：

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

计算并缓存 Peer 的地址（localAddress）和节点信息（peerEndpoint），可以通过 `GetLocalAddress()` 和 `GetPeerEndpoint()` 获取。

地址取自 `peer.address`，必须为 `host:port` 格式。如果 host 是 `0.0.0.0` 或 `::`，或者 `peer.addressAutoDetect` 为 true，则改用自动检测到的本机 IP。

#### GetServerConfig

构造并返回 Peer 的 gRPC 服务端配置，包括连接超时、TLS 证书和心跳参数等。

#### GetClientCertificate

返回 Peer 作为 gRPC 客户端连接其他节点时使用的 TLS 证书。未配置客户端证书时，使用服务端证书。
