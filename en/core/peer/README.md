## peer

> Source version: Fabric 1.4 and earlier

Implements the core functionality of a peer. The main parts are:

* Channel management (peer.go) creates and restores channels and holds the ledger, configuration, and other resources of each channel.
* Configuration (config.go) reads and caches settings such as the peer address, gRPC server options, and TLS certificates.
* Configuration transaction processing (configtx\_processor.go and configtx\_util.go) saves the channel configuration to the state database.
* The deliver service (deliverevents.go) sends blocks to clients.
