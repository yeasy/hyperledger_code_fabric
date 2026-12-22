### committer\_impl.go

> Source version: Fabric 1.4 and earlier

The LedgerCommitter struct implements the Committer interface.

```go
type LedgerCommitter struct {
	ledger.PeerLedger
	eventer ConfigBlockEventer
}
```

Its methods delegate to methods on the embedded ledger.

In version 1.0, the main commit method was `Commit(block *common.Block) error`. Version 1.1 split the process into two stages, preCommit and postCommit, to finalize block validation and commit the block.

#### NewLedgerCommitter

#### NewLedgerCommitterReactive

This factory function creates a committer instance. The peer calls it when initializing the ledger for each channel. See peer.go.

#### CommitWithPvtData

This method commits a block in three steps:

* preCommit validates the block and updates the block configuration before the commit.

* lc.PeerLedger.CommitWithPvtData calls the ledger's commit method to commit the block.

* postCommit creates and broadcasts a block event after the block has been committed to the ledger.
