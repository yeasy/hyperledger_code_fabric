## Peer Startup

> Source version: Fabric v3.1.5

`peer node start` is implemented by `internal/peer/node/start.go#serve()`, which assembles the ledger, chaincode, gossip and the public services in turn. **A peer does not process requests until it has restored every channel**, so startup takes noticeably longer with many channels or when databases must be rebuilt.

The diagram shows the five startup stages. Blue means that an interface is available, and a dashed outline means that it is not ready yet.

![When each peer interface becomes available during startup](_images/peer_start.svg)

### Preparing the Node

1. Read `core.yaml` and override it with environment variables that start with `CORE_`. The resulting configuration is written to the log, which is useful for checking the environment variables.
2. `newOperationsSystem()` creates the operations service and starts it at once. It provides metrics and health checks, and lets you view and change log levels. It starts before the other services, so it is available during startup.
3. Set the TLS options, message sizes and concurrency limits of the gRPC server. `initGrpcSemaphores()` limits concurrent requests to the endorsement, block delivery and Gateway services according to `peer.limits.concurrency`.
4. Get the signing identity from the local MSP. `common/crypto/expiration.go#TrackExpiration()` checks when the identity and TLS certificates expire and logs a warning one week ahead.

### Opening the Stores

`core/ledger/ledgermgmt/ledger_mgmt.go#NewLedgerMgr()` creates the ledger manager, and `core/ledger/kvledger/kv_ledger_provider.go#NewProvider()` opens the databases. An error here ends the process. Common causes are:

* **The directory is in use.** The ledger directory has a file lock. Only one `peer node` command can use it at a time.
* **The data format is too old.** Data from v1.4 must first be upgraded with `peer node upgrade-dbs`.
* **CouchDB cannot be reached.** The peer retries. `maxRetriesOnStartup` sets the number of attempts.

Ledgers that were only partly created are also cleaned up in this step.

### Preparing for Chaincode

1. Create the gRPC server for client requests. The port is open from now on, but requests are not processed yet.
2. `initGossipService()` creates the gossip service. See [Gossip and Private Data Distribution](gossip.md).
3. List the chaincodes installed on this peer.
4. Prepare the Docker client and the external builders. The peer cannot start if neither is configured.
5. Create the chaincode support service and start it on a separate port, 7052 by default, for chaincodes to connect to.
6. Deploy the system chaincodes `cscc`, `qscc` and `_lifecycle`. They run inside the peer process and can be disabled in `chaincode.system`.

Installed user chaincodes are built in the background. As the ledger of each channel opens, those whose definition is committed and approved by the organization are started in the background. See [Chaincode Startup](chaincode_start.md). Some chaincodes may not be ready when the peer starts serving requests.

### Restoring the Channels

`core/peer/peer.go#Peer.Initialize()` restores the channels that the peer has joined, one by one:

1. Open the ledger. If the state or history database is behind, bring it up to date from the block files. See [Ledger Storage and Recovery](ledger.md).
2. Read the latest channel configuration and create the channel resources, such as the MSP and policy managers. The peer stops if the configuration requires a capability that this version does not support.
3. Create the transaction validator and the transient store.
4. `gossip/service/gossip_service.go#GossipService.InitializeChannel()` starts gossip for the channel. `orgLeader` is true in the sample configuration, so the peer also begins receiving blocks from the ordering service.
5. Pass information about the chaincodes on the channel to gossip, for use by service discovery.

**If the ledger of a channel cannot be opened or its resources cannot be created, the peer usually just logs an error and moves on to the next channel.** A successful start does not mean that every channel is available. After a restart, check the channels with `peer channel list`, or look for `Failed to load` in the log.

### Starting to Serve

1. If `peer.discovery.enabled` is on, register [service discovery](discovery.md).
2. Register the endorsement service. Requests first pass through the filters configured in `peer.handlers.authFilters`.
3. If `peer.gateway.enabled` is on, register the Gateway service. It depends on service discovery. **If discovery is off, the Gateway does not start either**, and the log only has a warning.
4. Register the snapshot service.
5. Start the gRPC server and process requests.

After `peer node rollback` or `peer node reset`, the peer has to receive and process the removed blocks again. Until the ledger is back at its previous height, `resetLoop()` rejects endorsement requests on all channels, so that nothing is endorsed against old state. `peer channel list` also goes through the endorsement service and is not available during this time.

### Stopping the Node

On `SIGINT` or `SIGTERM`, the peer stops the chaincodes that it started, waiting at most 5 seconds, and exits. On `SIGUSR1`, it writes the stack traces of all goroutines to the log and keeps running. This helps when a peer does not respond. The signal handlers are only registered after the channels are restored, so they cannot be used to analyze a peer that hangs during startup.

### Checking That a Peer Is Ready

`/healthz` on the operations service only checks that Docker and CouchDB are available, and may report success before the channels are restored. Also check that:

* The log contains `Started peer with ID`, which means that the peer has finished restoring channels.
* `peer channel list` succeeds and shows the expected channels, which means that the peer is processing requests.
* The block height of each channel is close to that of other peers and grows when there are new transactions.

### Differences from Earlier Versions

* **v2.5:** Startup is essentially the same, but the `lscc` system chaincode is also deployed. The Gateway calls the endorser directly, without the filters.
* **v1.4:** There is no Gateway, snapshot service or external builder. `lscc` manages chaincodes.

For the v1.4 code, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/tree/v1.4).
