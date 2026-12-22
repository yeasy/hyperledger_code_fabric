## Debugging and Troubleshooting

> Source version: Fabric v3.1.5

When reading the source, it helps to follow a real transaction. When something goes wrong, the first task is to find the stage at which it failed. This chapter shows how to build and debug Fabric, and how to use logs and metrics to locate a problem.

### Building and Testing

`make native` builds all the main programs into `build/bin`. To build only one, give its name:

```bash
make peer
```

All dependencies of Fabric are in the `vendor` directory, so nothing is downloaded during the build. After changing the code, first run the unit tests of the packages involved:

```bash
go test ./core/ledger/kvledger/...
```

Some tests need Docker. For example, the CouchDB tests start a container.

The integration tests are in the `integration` directory, with one subdirectory per area. They start real peers and orderers and are **the best examples of complete workflows**:

| Directory | Scenarios |
|---|---|
| `integration/e2e` | Creating channels, deploying chaincode, submitting transactions |
| `integration/lifecycle` | The chaincode lifecycle |
| `integration/raft` | The Raft ordering service, including adding and removing consenters |
| `integration/smartbft` | The SmartBFT ordering service |
| `integration/pvtdata` | Private data distribution and reconciliation |
| `integration/gateway` | Submitting transactions through the Gateway |

To run one of them:

```bash
make integration-test INTEGRATION_TEST_SUITE=raft
```

The first run builds and pulls images and takes a long time.

### Using a Debugger

[Delve](https://github.com/go-delve/delve) is a debugger for Go. Turn off optimization and inlining when building. Otherwise breakpoints and variable values may be inaccurate:

```bash
go build -gcflags="all=-N -l" -o build/bin/peer ./cmd/peer
```

A program built this way has no version number. When it builds Go chaincode with Docker under the sample configuration, it uses the `fabric-ccenv` and `fabric-baseos` images with the `latest` tag, which must be available.

Then start the program with `dlv exec`. The arguments after `--` go to the program itself:

```bash
dlv exec build/bin/peer -- node start
```

The `FABRIC_CFG_PATH` environment variable sets the directory of the configuration files. The following functions are good places for a first breakpoint:

| Process | Function | Chapter |
|---|---|---|
| Receiving a proposal | `core/endorser/endorser.go#Endorser.ProcessProposal()` | [Endorsement](peer_endorse.md) |
| Running chaincode | `core/chaincode/handler.go#Handler.Execute()` | [Chaincode execution](peer_callChaincode.md) |
| Receiving a transaction | `orderer/common/broadcast/broadcast.go#Handler.ProcessMessage()` | [Broadcast](orderer_broadcast.md) |
| Writing a normal block | `orderer/common/multichannel/blockwriter.go#BlockWriter.WriteBlock()` | [After ordering](orderer_consume_msg.md) |
| Validating and committing a block | `gossip/privdata/coordinator.go#coordinator.StoreBlock()` | [Block commit](peer_commit.md) |
| Updating a channel configuration | `common/configtx/validator.go#ValidatorImpl.ProposeConfigUpdate()` | [Configuration updates](config_update.md) |

Other nodes keep running while one is stopped at a breakpoint, so endorsements may time out or Raft may elect a new leader. A single orderer causes less interference when debugging the ordering service.

To debug chaincode, start the peer in development mode with `peer node start --peer-chaincodedev`. You then start the chaincode yourself and can run it in a debugger, without packaging it again after each change. **This mode requires TLS to be off and is for development only.**

### Changing Log Levels

The `FABRIC_LOGGING_SPEC` environment variable sets the log levels, which can differ between modules. For example, to use `debug` for endorsement and chaincode and `info` for everything else:

```bash
export FABRIC_LOGGING_SPEC=info:endorser,chaincode=debug
```

The module name appears in square brackets on each log line. It is the name used in the source to create the logger. The most useful modules are:

| Problem | Modules |
|---|---|
| Endorsement and chaincode | `endorser`, `chaincode`, `dockercontroller` |
| Transaction validation | `committer.txvalidator`, `vscc`, `validation` |
| Ledger | `kvledger`, `lockbasedtxmgr`, `statecouchdb` |
| Private data | `gossip.privdata`, `pvtdatastorage`, `transientstore` |
| Policies | `policies`, `cauthdsl` |
| Ordering service | `orderer.common.broadcast`, `orderer.consensus.etcdraft`, `orderer.consensus.smartbft` |

You can change the levels of a running node through the operations service, without a restart:

```bash
curl -X PUT -d '{"spec":"info:gossip.privdata=debug"}' http://127.0.0.1:9443/logspec
```

Levels changed this way are lost after a restart. If the operations service uses TLS, `/logspec` and `/metrics` require a client certificate issued by one of the `clientRootCAs`.

### The Operations Service

`core/operations/system.go#System` provides the following endpoints. In the sample configuration, peers listen on port 9443 and orderers on port 8443:

| Endpoint | Purpose |
|---|---|
| `/logspec` | Query and change log levels |
| `/healthz` | On a peer, check that Docker and CouchDB are available if they are used. Orderers have no checks. |
| `/metrics` | Metrics in Prometheus format. Requires `metrics.provider` to be `prometheus`. |
| `/version` | Query the version |

For performance problems, start with these metrics:

| Metric | Meaning |
|---|---|
| `endorser_proposal_duration` | Time to process a proposal |
| `broadcast_validate_duration` | Time for an orderer to check a transaction |
| `broadcast_enqueue_duration` | Time to hand a checked transaction to the consensus module |
| `ledger_block_processing_time` | Time to check read-write conflicts and prepare the updates, not the total commit time |
| `ledger_blockstorage_and_pvtdata_commit_time` | Time to write the block and private data |
| `ledger_statedb_commit_time` | Time to update the state database |
| `gossip_privdata_fetch_duration` | Time to fetch missing private data |
| `ledger_transaction_count` | Number of transactions, by validation code |

For each block, the peer also logs the total time and the time of each stage:

```text
[mychannel] Committed block [12] with 10 transaction(s) in 35ms
(state_validation=5ms block_and_pvtdata_commit=12ms state_commit=15ms) commitHash=[...]
```

### Analyzing CPU Use and Blocking

If `peer.profile.enabled` is true, the peer serves the Go pprof interface on port 6060. The following command collects CPU data for 30 seconds:

```bash
go tool pprof "http://127.0.0.1:6060/debug/pprof/profile?seconds=30"
```

The corresponding orderer setting is `General.Profile.Enabled`. **This interface has no access control, and the sample configuration listens on all addresses.** In production, make it listen on the local machine only.

If a node does not respond, send it `SIGUSR1`. It writes the stack traces of all goroutines to the log and keeps running. During startup, a node only responds to this signal after it has restored its channels.

### Locating a Problem by Stage

When a transaction does not have the expected result, first find out how far it got:

| Symptom | Likely stage | Next step |
|---|---|---|
| No endorsement | Endorsement | Read the `endorser` log of the endorsing peer and the chaincode log |
| Endorsements differ | Endorsement | Check whether the chaincode uses times, random numbers or other nondeterministic data, and whether the peers have the same block height |
| The orderer returns an error | Ordering | Look up the [Broadcast status](orderer_broadcast.md) |
| The transaction is in a block but invalid | Validation | Look up the [validation code](peer_commit.md) |
| The block height stops growing | Receiving or committing blocks | Compare the heights of the peers and the orderers, and check whether the peer is waiting for private data |
| Peers have different data | Ledger | Compare the `commitHash` of the same block |

The commit hash is computed from the previous commit hash, the validation results and the state updates. If the hashes differ, look for the first block where they do. Equal hashes only mean that the results of processing were the same. They do not rule out a state database that was damaged or changed later.

To compare the states directly, generate a [snapshot](ledger.md) for the same block on each peer. Choose a block number that no peer has committed yet. Find the keys that differ with `ledgerutil compare`, and then the transactions that wrote them with `ledgerutil identifytxs`.

### Differences from Earlier Versions

* **v2.5:** The methods are essentially the same, without `integration/smartbft`. For `ledgerutil`, `compare` was introduced in v2.4, and `identifytxs` and `verify` in v2.5.
* **v1.4:** The operations service and `FABRIC_LOGGING_SPEC` were introduced in v1.4. There is no `ledgerutil`.
