#### store_impl.go

> Source version: Fabric 1.4 and earlier

`store` implements `Store`.

#### Prepare

1. Splits the `pvData` argument into `dataEntries` and `exporyEntries`.
2. The former contains all private data. The latter contains private data with a BTL (block time to live) setting.
3. Atomically writes `dataEntries`, `exporyEntries`, and `pendingCommitKey` (which indicates a pending commit) to the database.
4. Sets the `pending` flag to `true`.


#### commit

1. Deletes the `pendingCommitKey` flag from the database and updates `lastCommittedBlkkey` to the new block number.
2. Sets `batchPendind` to `false` and `lastCommittedBlock` to the latest block number in the object.
3. Starts a goroutine that scans all data with a BTL setting, deletes expired data, and removes the corresponding entries from the regular data set.

#### Rollback

1. Simply sets `batchPending` to `false`. The block write will be retried, so there is no need to delete data already written to the database.
   Subsequent blocks cannot be written until the failed write succeeds.
