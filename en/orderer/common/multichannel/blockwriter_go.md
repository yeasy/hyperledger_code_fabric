#### blockwriter.go

> Source version: Fabric 1.4 and earlier

Creates block files and writes them to the local ledger.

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

To prevent concurrent writes, BlockWriter uses a lock and starts a committer goroutine for each file write.

#### CreateNextBlock

Creates a block using the supplied contents and the next block number.

#### WriteConfigBlock

Parses the configuration envelope in the block to determine the channel header type.

* For HeaderType\_ORDERER\_TRANSACTION, it creates the control information and management handler for the new channel.

* For HeaderType\_CONFIG, it updates the channel configuration.

* Finally, it calls WriteBlock to append the block to the blockchain.

#### WriteBlock

Acquires the bw.committingBlock mutex and starts a goroutine to write the block. The goroutine releases the mutex when the write completes.

#### commitBlock

Only a thread that holds the bw.committingBlock mutex can call this function. It signs the latest block and appends it to the blockchain.
