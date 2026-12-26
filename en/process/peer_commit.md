## How a Peer Commits a Block

> Source version: Fabric v3.1.5

A peer receives blocks from the ordering service, validates their transactions and writes the blocks to its ledger. **Every transaction in a block is stored, valid or not, but only valid transactions update the world state.**

The diagram shows the five stages of committing a block. Signatures and endorsements can be checked in parallel, but conflict checks and writes must happen in order.

![From receiving a block to writing it](_images/peer_commit.svg)

### Receiving Blocks

`core/deliverservice/deliveryclient.go#deliverServiceImpl.StartDeliverForChannel()` creates a client according to the consensus type of the channel:

* Raft channels use `common/deliverclient/blocksprovider/deliverer.go#Deliverer`, which pulls blocks from one orderer and switches to another on error.
* SmartBFT channels use `common/deliverclient/blocksprovider/bft_deliverer.go#BFTDeliverer` by default. It pulls blocks from one orderer and block headers from the others. If the others have a new block that the current orderer does not send in time, the peer switches to another orderer.

For each block, `common/deliverclient/block_verification.go#BlockVerificationAssistant.VerifyBlock()` checks that the number is consecutive, that the hash chain is correct, and that the orderer signatures satisfy the `BlockValidation` policy.

`core/deliverservice/gossip_block_handler.go#GossipBlockHandler.HandleBlock()` adds verified blocks to a buffer. **In the v3.x sample configuration, every peer pulls blocks directly from the ordering service.** Gossip no longer forwards them (`peer.deliveryclient.blockGossipEnabled` is false).

`gossip/state/state.go#GossipStateProviderImpl.deliverPayloads()` takes blocks from the buffer in order and passes them to `gossip/privdata/coordinator.go#coordinator.StoreBlock()`. Blocks on the same channel are committed one at a time.

### Validating Transactions

`core/committer/txvalidator/router.go#ValidationRouter.Validate()` selects a validator according to the channel capabilities. With the `V2_0` application capability or higher, it uses `core/committer/txvalidator/v20/validator.go#TxValidator.Validate()`.

The validator checks the transactions in a block in parallel. `peer.validatorPoolSize` sets the number of workers, which defaults to the number of CPUs. For each transaction:

1. `core/common/validation/msgvalidation.go#ValidateTransaction()` checks the format, the creator's certificate and signature, and whether the transaction ID was computed correctly.
2. The transaction ID must not already exist in the ledger.
3. `core/committer/txvalidator/v20/plugindispatcher/dispatcher.go#dispatcherImpl.Dispatch()` checks the endorsements. A transaction that writes data of several chaincodes must satisfy the endorsement policy of each one.

The validation plugin named in the chaincode definition checks the endorsements. The default is `vscc`, implemented by `core/handlers/validation/builtin/default_validation.go#DefaultValidation.Validate()`. It also checks key-level endorsement policies and the endorsement policies of private data collections.

The validator fills `txidArray` only for transactions that passed these checks. For each ID it keeps the first such transaction for further checks and marks later matches `DUPLICATE_TXID`. It writes one validation code per transaction to `TRANSACTIONS_FILTER` in the block metadata.

A config transaction that passes takes effect on the channel immediately.

### Collecting Private Data

The public read-write set contains only hashes of private data, so the original data must be obtained separately. `gossip/privdata/pvtdataprovider.go#PvtdataProvider.RetrievePvtdata()` first determines which data this organization may store, then looks in these places in order:

1. Data received together with the block
2. The local transient store, which may hold data saved during endorsement
3. Other peers that are members of the same private data collection

`peer.gossip.pvtData.pullRetryThreshold` limits the time spent on other peers. The sample value is 60 seconds. **After that, the block is committed anyway.** The missing data is recorded, and `gossip/privdata/reconcile.go#Reconciler` fetches it in the background.

If the private data of many transactions is not distributed in time, block commits therefore slow down noticeably.

### Committing to the Ledger

`core/ledger/kvledger/kv_ledger.go#kvLedger.CommitLegacy()` calls `commit()`, which performs the following steps.

#### Checking Read Conflicts

`core/ledger/kvledger/txmgmt/validation/validator.go#validator.validateAndPrepareBatch()` runs multiversion concurrency control (MVCC) checks on the transactions that are still valid, in block order:

* `validateReadSet()` compares the version of each key in the read set with the current version. A mismatch is marked `MVCC_READ_CONFLICT`.
* `validateRangeQueries()` runs range queries again. A changed result is marked `PHANTOM_READ_CONFLICT`.
* `validateNsHashedReadSets()` checks reads of private data.

If several transactions in a block read and update the same key, **at most one can pass**. Once one passes, its writes join the pending update batch, and any later transaction that read the key is marked as a conflict, even if it read the current version. Only earlier valid writes count. Suppose the current version is 2. The first transaction read version 1, so it fails the check. The second read version 2 and may still pass.

Rich queries are not executed again. The versions of the returned keys are still checked, but new keys that match the query are not detected, so a transaction that will be committed should not depend on a rich query result being complete. The results of range queries and rich queries on private data are not added to the read set. These queries only work in read-only transactions and return an error if the same transaction also writes.

#### Writing to Storage

The write sets of the valid transactions are merged into one batch. The peer then performs these steps in order:

1. Compute the commit hash and store it in the block metadata. It covers the validation codes, the state updates and the previous commit hash, so it can be used to compare the state of different peers.
2. `commitToPvtAndBlockStore()` stores the private data and then appends the block to the block files.
3. `core/ledger/kvledger/txmgmt/txmgr/lockbased_txmgr.go#LockBasedTxMgr.Commit()` updates the state database, which can be GoLevelDB or CouchDB. It holds the write lock of `commitRWLock` during the update, so new simulations have to wait.
4. Update the history database, unless `ledger.history.enableHistoryDatabase` is false.

**The block files are the basis for recovery.** If a peer stops after writing a block, its state and history databases fall behind. On the next start, `recoverDBs()` brings them up to date from the block files.

### Notifications After the Commit

`sendCommitNotification()` sends the validation code of each transaction to the Gateway service, which uses it to answer `CommitStatus` requests. Clients that listen to the event service also receive the new block.

After a successful commit, the peer purges the private data it has used from the transient store in the background.

### Handling Failures

An invalid transaction does not stop the block from being committed. These cases are different:

* If the validation plugin cannot run, for example because of a database error, the peer stops processing further blocks on that channel.
* Any other commit error crashes the peer process, so that it does not continue in an uncertain state.

### Common Validation Codes

| Code | Meaning |
|---|---|
| `VALID` | The transaction is valid |
| `ENDORSEMENT_POLICY_FAILURE` | The endorsement policy is not satisfied |
| `MVCC_READ_CONFLICT` | Another transaction changed a key that was read |
| `PHANTOM_READ_CONFLICT` | The result of a range query has changed |
| `DUPLICATE_TXID` | The transaction ID is a duplicate |
| `BAD_CREATOR_SIGNATURE` | The creator's signature or certificate is invalid |
| `INVALID_CHAINCODE` | The chaincode definition is missing, or the chaincode details do not match |

### Differences from Earlier Versions

* **v2.5:** The commit process is largely the same, with a single type of block client. In the sample configuration, peers forward blocks within their organization through gossip.
* **v1.4:** It uses the older transaction validator and has no commit notifications. The commit hash was added in v1.4.2.

For the full v1.4 analysis, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/peer_commit.md).
