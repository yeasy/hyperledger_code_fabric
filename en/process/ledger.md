## Ledger Storage and Recovery

> Source version: Fabric v3.1.5

Each channel has its own ledger on a peer, made up of several stores. **The block files and the private data store are the sources of data. The other stores can normally be rebuilt from them.** Channels joined from a snapshot are an exception, because the peer does not have the earlier blocks. For the order of writes, see [How a Peer Commits a Block](peer_commit.md). This chapter explains how data is stored, queried and recovered.

The diagram uses a stop while committing block 99 as an example and shows where each store gets the missing data after a restart.

![How each store recovers after a stop in the middle of a write](_images/ledger_stores.svg)

### Locations

By default, ledgers are in the `ledgersData` directory under `peer.fileSystemPath`. `core/ledger/kvledger/ledger_filepath.go` defines the layout:

| Directory | Contents |
|---|---|
| `chains/chains/<channel>` | Block files. A new file is started at 64 MiB. |
| `chains/index` | The block index |
| `stateLeveldb` | The state database, unless CouchDB is used |
| `historyLeveldb` | The history database |
| `pvtdataStore` | The private data store |
| `configHistory` | The configuration history of private data collections |
| `bookkeeper` | Records such as private data expiry and snapshot requests |

Apart from the block files, all local stores use GoLevelDB. Channels share a database and are separated by key prefixes.

### Block Files

`common/ledger/blkstorage/blockfile_mgr.go#blockfileMgr.addBlock()` checks the block number and the hash of the previous block, appends the block to the current file and updates the index.

The index records where each block and transaction is in the files. It supports lookups by:

* Block number
* Block hash
* Transaction ID, which also returns the validation code
* Block number and transaction number

The check for duplicate transaction IDs uses this index too.

### State Database

`core/ledger/kvledger/txmgmt/statedb/statedb.go#VersionedDB` defines the interface of the state database. Each record has a namespace, key, value, version and metadata:

* **The namespace** is usually the chaincode name, so the keys of different chaincodes do not collide.
* **The version** is the block number and transaction number of the last write to the key. It is used to check for read-write conflicts.
* **The metadata** holds information such as key-level endorsement policies.

Private data has its own namespaces: `<chaincode>$$p<collection>` for the data and `<chaincode>$$h<collection>` for the hashes. **Every peer on the channel has the hashes. Only collection members have the data.**

#### Choosing a Database

`ledger.state.stateDatabase` selects the database:

| | GoLevelDB | CouchDB |
|---|---|---|
| Runs | Inside the peer process | As a separate process, accessed over HTTP |
| Rich queries | Not supported | Supported for JSON values |
| Limits on keys | Non-empty UTF-8 strings | Non-empty UTF-8 strings that do not start with `_` |
| Use it for | Queries by key or key range | Queries by field |

If queries by key are enough, choose GoLevelDB. With CouchDB, each namespace has its own database. The peer uses bulk requests and a cache (`cacheSize`) to reduce the number of requests.

Rich queries should have indexes. Put the index files in `META-INF/statedb/couchdb/indexes` in the chaincode package. `core/ledger/kvledger/txmgmt/privacyenabledstate/db.go#DB.HandleChaincodeDeploy()` creates them once the chaincode is installed on the peer, approved by its organization and committed. A failure is only logged and does not stop the chaincode.

**Rich queries are not protected against phantom reads.** For the reason, see [How a Peer Commits a Block](peer_commit.md). If a transaction writes data based on a rich query, the chaincode must make sure in some other way that the result is still valid.

Never change data in CouchDB directly. The state would then differ from that of other peers.

### History Database

The history database only records which transactions changed a key. **It does not store the values.** When chaincode calls `GetHistoryForKey`, the peer finds the transactions in the history database, reads the values from the block files, and returns them from newest to oldest.

Note the following:

* Only public writes of valid transactions are recorded, not private data or metadata.
* The results are not added to the read set, and changes are not detected at commit. Do not base writes on history queries.
* History queries are not available if `ledger.history.enableHistoryDatabase` is off.

### Private Data Store

`core/ledger/pvtdatastorage/store.go#Store.Commit()` stores private data by block. It also records which data is missing, so that it can be fetched in the background.

Private data is removed in two ways:

* **Expiry:** If the `blockToLive` of the collection is greater than 0, data expires after that many more blocks. `0` keeps it forever.
* **Purging:** Chaincode calls `PurgePrivateData`, which requires the `V2_5` application capability.

In both cases, a block commit removes the data from the state database, and a background task later removes it from the private data store. The task runs every `purgeInterval` blocks, 100 by default. **Hashes in blocks are never removed**, so they can still prove that the data existed.

### Recovery at Startup

A block is written to several stores in turn, so a crash can leave them at different heights. When `core/ledger/kvledger/kv_ledger.go#newKVLedger()` opens a ledger, it calls `recoverDBs()`:

1. Compare the heights of the state and history databases with that of the block files.
2. If a database is behind, read the missing blocks from the files and apply them again. Private data comes from the private data store.
3. If a database is ahead of the block files, refuse to open the ledger and ask the operator to drop the database. The usual cause is CouchDB: `peer node rollback` and `reset` do not drop its state databases, so you must drop them yourself. The peer still starts, but the channel is not available.

Rebuilding uses the same process. `peer node rebuild-dbs` deletes the stores that can be rebuilt, and the next start processes every block again. With many blocks, this takes a long time. The command refuses to run if any channel was joined from a snapshot, because the peer does not have the earlier blocks. The same applies to `peer node reset` and `peer node rollback`.

### Snapshots

A snapshot holds the state of a channel at a given block. A new peer can use it to join the channel. See [Joining a Peer to a Channel](channel_join.md). The following command generates a snapshot once the given block is committed. If the block number is 0 or missing, the latest block is used. A number below the latest block is rejected:

```bash
peer snapshot submitrequest -c mychannel -b 1000 --peerAddress peer0.org1.example.com:7051
```

If the peer uses TLS, also give the TLS root certificate with `--tlsRootCertFile`.

`core/ledger/kvledger/snapshot_mgmt.go#kvLedger.processSnapshotMgmtEvents()` coordinates snapshots with block commits. **The channel does not commit blocks while a snapshot is being generated**, but it can still endorse and answer queries. Generate snapshots when the load is low, or use a dedicated peer.

`core/ledger/kvledger/snapshot.go#kvLedger.generateSnapshot()` writes to a temporary directory and then moves the result to `completed/<channel>/<block number>` under `ledger.snapshots.rootDir`. The main files are:

| File | Contents |
|---|---|
| `txids.data` | All transaction IDs, used to detect duplicates |
| `public_state.data` | The public state |
| `private_state_hashes.data` | The hashes of private data |
| `confighistory.data` | The configuration history of private data collections |
| `_snapshot_signable_metadata.json` | The channel name, block information and the hash of each file |

A snapshot has no blocks, history or private data. Organizations can compare the snapshots they generate for the same block. Matching hashes mean that their states are the same. The metadata includes the type of state database, so only compare peers that use the same type.

### Differences from Earlier Versions

* **v2.5:** The storage layout is essentially the same. `PurgePrivateData` was introduced in v2.5.
* **v1.4:** There are no snapshots. The state database, history database and block index use different formats. When upgrading from v1.4 to v2.x, run `peer node upgrade-dbs`, after which the peer rebuilds them.
