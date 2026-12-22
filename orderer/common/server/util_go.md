#### util.go

> 源码版本：Fabric 1.4 及更早版本

几个辅助函数。

#### createLedgerFactory

根据配置的账本类型，创建账本工厂实例：

* file：文件账本，调用 `fileledger.New(ld, metricsProvider)` 创建，区块保存在 ld 的 chains 子目录下。
* json：JSON 账本，调用 `jsonledger.New(ld)` 创建。
* ram 及其他取值：内存账本，调用 `ramledger.New(int(conf.RAMLedger.HistorySize))` 创建。

其中 ld 为 FileLedger.Location 指定的目录，未指定时使用新建的临时目录。

#### createTempDir 和 createSubDir

分别用于创建临时目录和子目录，失败时 panic。
