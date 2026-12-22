### peerclient.go

> Source version: Fabric 1.4 and earlier

PeerClient implements the operations used to communicate with a peer.

#### NewPeerClientFromEnv

Creates a PeerClient using settings from the configuration file.

* Calls configFromEnv to retrieve the peer settings from the global configuration through viper.
* Calls NewGRPCClient to create a GRPCClient from the settings.
* Builds and returns a PeerClient using the gRPC client and the remaining settings.

#### Endorser

Calls NewConnection with the peer address, then passes the connection to NewEndorserClient to create and return an EndorserClient.

#### Admin

Calls NewConnection with the peer address, then passes the connection to NewAdminClient to create and return an AdminClient.

#### GetEndorserClient

* Calls NewPeerClientFromEnv to obtain a PeerClient.
* Calls Endorser to obtain an EndorserClient.

#### GetAdminClient

* Calls NewPeerClientFromEnv to obtain a PeerClient.

* Calls Admin to obtain an AdminClient.
