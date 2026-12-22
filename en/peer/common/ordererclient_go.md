### ordererclient.go

> Source version: Fabric 1.4 and earlier

OrdererClient wraps communication with an orderer.

#### NewOrdererClientFromEnv

Creates an OrdererClient from the configuration.

* Calls `configFromEnv()` to read the orderer settings.
* Calls `NewGRPCClient()` to create a GRPCClient.
* Builds an OrdererClient from the GRPCClient, the address, and the other settings.

#### Broadcast

Connects to the orderer address, opens a Broadcast stream on the AtomicBroadcast service, and returns an AtomicBroadcast\_BroadcastClient.

#### Deliver

Connects to the orderer address, opens a Deliver stream on the AtomicBroadcast service, and returns an AtomicBroadcast\_DeliverClient.

#### Certificate

Returns the client TLS certificate, or an empty certificate if none is configured.
