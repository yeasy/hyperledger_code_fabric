# peer

> Source version: Fabric v3.1.5

The `peer` program is both the peer node and a command-line management tool. Its entry point is `cmd/peer/main.go`. **The implementation is in `internal/peer`**, which was the `peer` directory in earlier versions.

### Subcommands

| Subcommand | Purpose |
|---|---|
| `peer node` | Starts and maintains the node |
| `peer channel` | Joins channels, fetches blocks and updates channel configuration. See [Joining a Peer to a Channel](../process/channel_join.md) |
| `peer lifecycle chaincode` | Manages chaincode. See [Packaging and Installing Chaincode](../process/cc_install.md) |
| `peer chaincode` | [Invokes](../process/cc_invoke.md) and [queries](../process/cc_query.md) chaincode |
| `peer snapshot` | Requests ledger snapshots |
| `peer version` | Shows the version |

`peer channel` and `peer chaincode` use `InitCmdFactory()` to open the connections each subcommand needs. For example, `peer chaincode query` connects only to a peer, while `peer chaincode invoke` also connects to an orderer. Client commands that sign requests use the local MSP as the signing identity. Therefore, **the MSP directory in `core.yaml` or the environment variables determines the identity that a command uses.**

### Starting the Node

`internal/peer/node/start.go#serve()` implements `peer node start`. The main steps are listed below. For details, see [Peer Startup](../process/peer_start.md).

1. Read the configuration and start logging and the operations service.
2. Create the ledger manager, the gRPC server and the gossip service.
3. Create the chaincode runtime and deploy the system chaincodes.
4. `core/peer/peer.go#Peer.Initialize()` opens the ledgers of the joined channels, restores the channels and starts to receive blocks.
5. Register and start the external services.

The node provides these gRPC services:

| Service | Purpose |
|---|---|
| `Endorser` | Handles transaction proposals |
| `Gateway` | Submits transactions for applications |
| `Deliver` | Delivers blocks and events |
| `Discovery` | Service discovery |
| `Gossip` | Communicates with other peers |
| `Snapshot` | Generates ledger snapshots |

The `ChaincodeSupport` service, to which chaincode connects, has its own listen address.

### Maintaining the Ledger

Stop the node before running these commands:

* `peer node rebuild-dbs` drops the state database and others, which are rebuilt from the block files at the next start.
* `peer node rollback` rolls a channel back to a given block.
* `peer node reset` resets all channels to the genesis block.
* `peer node unjoin` leaves a channel and deletes its data.
* `peer node upgrade-dbs` upgrades the database format.

`rebuild-dbs`, `rollback` and `reset` refuse to run if the peer joined any of its channels from a snapshot.

For Fabric 1.4 and earlier, see the [appendix](../legacy/README.md).
