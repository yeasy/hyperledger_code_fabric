#### store\_impl.go

> Source version: Fabric 1.4 and earlier

The `store` structure implements the `Store` interface and keeps its data in LevelDB.

#### Prepare

1. Checks that no data is waiting to be committed and that the block number is the next one to commit.
2. Splits the private data into three kinds of entries. dataEntries hold the private data itself. expiryEntries record when data with a BTL (block to live) setting expires. missingDataEntries record private data that is missing.
3. Writes these entries and pendingCommitKey, which marks a pending commit, to the database in one batch.
4. Sets batchPending to true.

#### Commit

1. Deletes pendingCommitKey and updates lastCommittedBlkkey to the new block number in one batch.
2. Sets batchPending to false and lastCommittedBlock to the new block number.
3. Every `ledger.pvtdataStore.purgeInterval` blocks (100 by default), starts a goroutine that uses expiryEntries to delete expired private data and the related entries.
