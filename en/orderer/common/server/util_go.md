#### util.go

> Source version: Fabric 1.4 and earlier

Several general-purpose utility functions.

#### createLedgerFactory

Creates a ledger factory for the configured ledger type.

* For a file ledger, it calls fileledger.New\(ld\).
* For a JSON ledger, it calls jsonledger.New\(ld\).
* Otherwise, it calls ramledger.New\(int\(conf.RAMLedger.HistorySize\)\) to create an in-memory ledger.



#### createTempDir

#### createSubDir

These functions call functions in the os package to create a temporary directory or a subdirectory.
