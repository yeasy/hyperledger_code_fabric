#### util.go

> Source version: Fabric 1.4 and earlier

Several helper functions.

#### createLedgerFactory

Creates a ledger factory for the configured ledger type:

* file: Calls `fileledger.New(ld, metricsProvider)` to create a file ledger. Blocks are stored in the chains subdirectory of ld.
* json: Calls `jsonledger.New(ld)` to create a JSON ledger.
* ram or any other value: Calls `ramledger.New(int(conf.RAMLedger.HistorySize))` to create an in-memory ledger.

Here, ld is the directory specified by FileLedger.Location. If none is specified, a new temporary directory is used.

#### createTempDir and createSubDir

These functions create a temporary directory and a subdirectory, respectively, and panic on failure.
