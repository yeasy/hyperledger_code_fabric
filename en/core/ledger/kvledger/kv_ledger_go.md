#### kv_ledger.go

> Source version: Fabric 1.4 and earlier

Implements a peer ledger struct that supports key-value pairs.

```go
type kvLedger struct {
	ledgerID               string
	blockStore             *ledgerstorage.Store
	txtmgmt                txmgr.TxMgr
	historyDB              historydb.HistoryDB
	configHistoryRetriever ledger.ConfigHistoryRetriever
	blockAPIsRWLock        *sync.RWMutex
}
```
