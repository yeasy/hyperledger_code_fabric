#### kv\_ledger.go

> Source version: Fabric 1.4 and earlier

The kvLedger structure implements the PeerLedger interface and stores the world state as key-value pairs.

```go
type kvLedger struct {
	ledgerID               string
	blockStore             *ledgerstorage.Store
	txtmgmt                txmgr.TxMgr
	historyDB              historydb.HistoryDB
	configHistoryRetriever ledger.ConfigHistoryRetriever
	blockAPIsRWLock        *sync.RWMutex
	stats                  *ledgerStats
	commitHash             []byte
}
```

When `newKVLedger()` opens a ledger, it checks whether the state database or the history database is behind the block store. If so, it updates them again from the missing blocks.

`CommitWithPvtData()` commits a block and its private data as follows.

* It runs MVCC checks on the transactions, marks those with an outdated read set as invalid, and prepares the state updates.
* It computes the commit hash (commitHash) and writes it to the block metadata.
* It writes the private data and the block to storage.
* It updates the state database.
* It updates the history database, if that is enabled.
