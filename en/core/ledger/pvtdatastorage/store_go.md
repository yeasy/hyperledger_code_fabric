#### store.go

> Source version: Fabric 1.4 and earlier

The `Store` interface in this package manages persistent storage for the ledger's private write sets.
Private data and ledger blocks must be written in sync, so the two writes must be logically atomic. The `Store` implementation
must support a two-phase commit protocol with operations such as commit and rollback. First, `Prepare` passes the private data
to `Store`. Once the block write finishes, the caller invokes `Commit` or `Rollback` depending on whether the write succeeded.
The `Store` implementation must work correctly even if the program crashes between `Prepare` and `Commit/Rollback`.
