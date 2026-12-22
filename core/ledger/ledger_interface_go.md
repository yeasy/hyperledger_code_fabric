### ledger\_interface.go

> 源码版本：Fabric 1.4 及更早版本

定义账本相关的接口。

主要包括：

* PeerLedgerProvider：创建、打开和列出账本。
* PeerLedger：Peer 侧的账本，每个通道一个。与 orderer 侧账本相比，它记录了每个交易的验证结果，并提供状态查询、模拟执行、私有数据提交等方法。
* QueryExecutor：查询世界状态和私有数据。
* HistoryQueryExecutor：查询某个键的历史值，需要启用历史数据库。
* TxSimulator：在背书阶段使用，在账本当前状态上模拟执行交易，生成读写集。它包括 QueryExecutor 的所有方法，另外提供写操作。
