## Orderer Startup

> Source version: Fabric v3.1.5

The `orderer` command starts in `cmd/orderer/main.go`, which only calls `orderer/common/server/main.go#Main()`. The diagram shows the five startup stages. Blue means that an interface is available, and a dashed outline means that it does not serve requests yet.

![When each orderer interface becomes available during startup](_images/orderer_common_server_Start.svg)

The command has two subcommands. `start` starts the node and is the default. `version` prints version information.

### Preparing the Node

1. `orderer/common/localconfig/config.go#Load()` reads `orderer.yaml` and applies overrides from environment variables that start with `ORDERER_`. `initializeLogging()` then sets up logging.
2. `loadLocalMSP()` loads the local MSP and provides the default signing identity. The node signs blocks with it.
3. `newOperationsSystem()` creates the operations service, which provides metrics, health checks, log levels and version information.
4. `initializeServerConfig()` collects the TLS, keepalive and message size settings. `initializeGrpcServer()` creates the gRPC server for client requests, which does not accept requests yet.

### Opening the Ledgers

`createLedgerFactory()` creates the factory that opens the ledger of each channel.

**Fabric v3.x no longer supports the system channel.** The next action depends on `General.BootstrapMethod`:

* `none` (the default): `verifyNoSystemChannel()` and `verifyNoSystemChannelJoinBlock()` confirm that neither the ledgers nor the pending joins contain a system channel. If one does, startup stops.
* `file`: startup fails immediately. Earlier versions used this method to create the system channel from a genesis block.

A network that still has a system channel must therefore remove it before upgrading to v3.x.

### Preparing Cluster Communication

Orderers also talk to each other over gRPC and require mutual TLS. `reuseListener()` chooses the listener:

* If `General.Cluster` has no listener settings, the cluster shares the listener for client requests. TLS must then be enabled.
* Otherwise, `configureClusterListener()` creates a separate server. The address, port, server certificate and private key must all be set.

`common/crypto/expiration.go#TrackExpiration()` then checks when the identity certificate of the node expires. With TLS enabled, it also checks the TLS certificates of the server and the cluster client. It logs a warning one week in advance.

### Restoring the Channels

`initializeMultichannelRegistrar()` creates the `Registrar`, which manages channels, and registers two consensus plugins:

* `etcdraft`, created by `orderer/consensus/etcdraft/consenter.go#New()`
* `BFT`, created by `orderer/consensus/smartbft/consenter.go#New()`

`orderer/common/multichannel/registrar.go#Registrar.Initialize()` then restores the channels that the node has joined:

1. `loadJoinBlocks()` reads unfinished join requests. When a node joins a channel, it saves the join block first and deletes it once the join is complete. A node that stops in between can therefore resume.
2. `discoverLedgers()` finds the existing ledgers and removes empty ones that have no join block.
3. `initAppChannels()` checks the config block of each channel. If this node is in the consenter list, it creates a `ChainSupport`. Otherwise, it creates a follower. A consenter that joined with a later config block and has not caught up yet also starts as a follower and becomes a consenter after it catches up.
4. `startChannels()` starts all the channels.

**There may be no channels at this point.** This is normal for a new node, which joins channels later through the admin service. See [Creating a Channel](channel_create.md).

### Serving Requests

1. `newAdminServer()` creates the admin service and registers the channel participation API (`/participation/v1/`). It listens on `127.0.0.1:9443` in the sample configuration. The `osnadmin` command calls this API.
2. `NewServer()` creates the object that handles `Broadcast` and `Deliver` requests.
3. If the cluster has its own listener, the cluster server starts.
4. If `General.Throttling.Rate` is greater than 0, `ThrottlingAtomicBroadcast` limits submissions. The value is the total number of transactions per second. It is divided evenly among active clients and, separately, among their organizations. Clients are identified by certificate, so throttling only applies to mutual TLS connections.
5. The node registers the `AtomicBroadcast` service, starts the gRPC server and begins to handle requests.

### Differences from Earlier Versions

* **v2.5:** It supports the `file` method and the system channel, registers the `etcdraft`, `solo` and `kafka` plugins, and has no submission throttling.
* **v1.4:** It requires a system channel at startup and has no admin service or channel participation API.

For the full v1.4 analysis, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/orderer_start.md).
