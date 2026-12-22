### ordererclient.go

> Source version: Fabric 1.4 and earlier

OrdererClient implements the operations used to communicate with an orderer.

#### NewOrdererClientFromEnv

Creates an OrdererClient using settings from the configuration file.

* Calls configFromEnv to retrieve the orderer settings from the global configuration through viper.
* Calls NewGRPCClient to create a GRPCClient from the settings.
* Builds and returns an OrdererClient using the gRPC client and the remaining settings.

#### Broadcast

Calls NewConnection with the orderer address, then uses the connection to create a gRPC stream with NewClientStream. Returns an AtomicBroadcast\_BroadcastClient.

#### Deliver

Calls NewConnection with the orderer address, then uses the connection to create a gRPC stream with NewClientStream. Returns an AtomicBroadcast\_DeliverClient.

#### Certificate

Returns the TLS credentials if the server requires authentication.
