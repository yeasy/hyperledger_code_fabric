#### blockwriter.go

> 源码版本：Fabric 1.4 及更早版本

BlockWriter 负责创建区块，并将其写入通道的账本。

```go
type BlockWriter struct {
	support            blockWriterSupport
	registrar          *Registrar
	lastConfigBlockNum uint64
	lastConfigSeq      uint64
	lastBlock          *cb.Block
	committingBlock    sync.Mutex
}
```

区块由单独的协程异步写入，committingBlock 锁保证前一个区块写入完成后才开始写入下一个区块。

#### CreateNextBlock

用给定的消息创建下一个区块，填入区块编号、前一区块的哈希和数据哈希。

#### WriteConfigBlock

写入包含配置交易的区块。先解析配置交易的通道头部，按类型处理：

* ORDERER_TRANSACTION：调用 `registrar.newChain` 创建并启动新通道。
* CONFIG：校验新配置，待前一个区块写入完成后，更新通道的配置。

最后调用 WriteBlock 写入区块。

#### WriteBlock

获取 committingBlock 锁，将给定的区块记为 lastBlock，然后启动一个协程调用 commitBlock 写入区块，写入完成后释放锁。WriteBlock 无需等待写入完成即返回。

#### commitBlock

只能在持有 committingBlock 锁时调用。先填写区块元数据，包括共识模块的元数据、最近一个配置区块的编号和 Orderer 的签名，再将区块追加到账本。
