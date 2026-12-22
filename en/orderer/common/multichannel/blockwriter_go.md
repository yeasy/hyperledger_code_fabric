#### blockwriter.go

> Source version: Fabric 1.4 and earlier

BlockWriter creates blocks and writes them to the channel's ledger.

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

A separate goroutine writes each block asynchronously. The committingBlock lock ensures that a block is written only after the previous one has been completely written.

#### CreateNextBlock

Creates the next block from the given messages and fills in the block number, the hash of the previous block, and the data hash.

#### WriteConfigBlock

Writes a block that contains a configuration transaction. It first parses the channel header of the configuration transaction and acts according to its type:

* ORDERER_TRANSACTION: Calls `registrar.newChain` to create and start the new channel.
* CONFIG: Validates the new configuration, waits for the previous block to be written, and then updates the channel configuration.

Finally, it calls WriteBlock to write the block.

#### WriteBlock

Acquires the committingBlock lock, records the given block as lastBlock, and starts a goroutine that calls commitBlock to write the block and then releases the lock. WriteBlock returns without waiting for the write to complete.

#### commitBlock

Must be called only while the committingBlock lock is held. It fills in the block metadata, which includes the consensus module's metadata, the number of the most recent configuration block, and the orderer's signature. It then appends the block to the ledger.
