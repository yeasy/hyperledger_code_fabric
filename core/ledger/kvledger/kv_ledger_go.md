#### kv_ledger.go

> 源码版本：Fabric 1.4 及更早版本

实现一个支持键值对的 peer 账本结构体。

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

