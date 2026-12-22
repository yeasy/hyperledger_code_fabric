#### store.go

> Source version: Fabric 1.4 and earlier

The `Store` interface persists the private write sets of a ledger.

Private data and blocks are kept in different stores, but the two writes should be logically atomic. `Store` therefore commits in two phases. `Prepare()` is called first to write the private data. After the block has been written to the block store, `Commit()` is called to finish the commit.

An implementation of `Store` must be able to recover if the program crashes between the two calls. 1.4.12 has no `Rollback()` method. If the peer finds uncommitted private data after a restart, it simply calls `Commit()`.
