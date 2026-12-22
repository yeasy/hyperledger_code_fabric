### peerclient.go

> Source version: Fabric 1.4 and earlier

PeerClient wraps communication with a peer.

#### NewPeerClientFromEnv

Creates a PeerClient from the configuration. The steps are the same as in [NewOrdererClientFromEnv](ordererclient_go.md), but it reads the peer settings. `NewPeerClientForAddress()` uses the address and TLS root certificate passed to it instead.

#### Endorser

Connects to the peer address and returns an EndorserClient.

#### Admin

Connects to the peer address and returns an AdminClient.

#### GetEndorserClient

Creates a PeerClient with `NewPeerClientForAddress()` if an address is given, or with `NewPeerClientFromEnv()` otherwise, and then calls `Endorser()`.

#### GetAdminClient

Creates a PeerClient with `NewPeerClientFromEnv()` and then calls `Admin()`.
