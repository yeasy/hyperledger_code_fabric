### peerclient.go

> 源码版本：Fabric 1.4 及更早版本

PeerClient 封装与 Peer 的通信。

#### NewPeerClientFromEnv

根据配置创建 PeerClient，过程与 [NewOrdererClientFromEnv](ordererclient_go.md) 相同，只是读取 peer 相关配置。`NewPeerClientForAddress()` 则使用传入的地址和 TLS 根证书。

#### Endorser

连接 Peer 地址，返回 EndorserClient。

#### Admin

连接 Peer 地址，返回 AdminClient。

#### GetEndorserClient

如果传入了地址，用 `NewPeerClientForAddress()` 创建 PeerClient，否则用 `NewPeerClientFromEnv()`，再调用 `Endorser()`。

#### GetAdminClient

用 `NewPeerClientFromEnv()` 创建 PeerClient，再调用 `Admin()`。
