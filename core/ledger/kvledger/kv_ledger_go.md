#### kv\_ledger.go

> 源码版本：Fabric 1.4 及更早版本

kvLedger 结构实现 PeerLedger 接口，以键值对形式保存世界状态。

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

`newKVLedger()` 打开账本时，如果状态数据库或历史数据库落后于区块存储，会用缺少的区块重新更新它们。

`CommitWithPvtData()` 提交区块和私有数据，过程如下：

* 对交易进行 MVCC 检查，将读集已过期的交易标记为无效，并准备状态更新；
* 计算提交哈希（commitHash），写入区块元数据；
* 将私有数据和区块写入存储；
* 更新状态数据库；
* 如果启用了历史数据库，更新历史数据库。
