### committer\_impl.go

> Source version: Fabric 1.4 and earlier

The LedgerCommitter structure implements the Committer interface.

```go
type LedgerCommitter struct {
	PeerLedgerSupport
	eventer ConfigBlockEventer
}
```

Most of its methods simply call the embedded PeerLedgerSupport, which is the ledger.

#### NewLedgerCommitter and NewLedgerCommitterReactive

These functions create a LedgerCommitter instance. The second one also takes a callback, eventer, which is called when a configuration block arrives. The peer uses the second one when it creates the resources for each channel. See core/peer/peer.go.

#### CommitWithPvtData

Commits a block and its private data as follows.

* It calls `preCommit()`. For a configuration block, this calls eventer to update the current configuration block kept by the peer.
* It calls the ledger's `CommitWithPvtData()` method to commit the data.

This method does not validate transactions. [txvalidator](txvalidator/README.md) validates them before the commit.
