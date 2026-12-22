### config.go

> Source version: Fabric 1.4 and earlier

Defines the configuration structures for gRPC servers and clients (ServerConfig, ClientConfig, SecureOptions, and KeepaliveOptions) and their default values, such as a maximum message size of 100 MB and a connection timeout of 5 seconds.

`ServerKeepaliveOptions()` and `ClientKeepaliveOptions()` convert the keepalive parameters to gRPC options.
