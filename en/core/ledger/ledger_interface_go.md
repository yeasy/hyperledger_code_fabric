### ledger_interface.go

> Source version: Fabric 1.4 and earlier

Defines interfaces for ledger data structures.

The main interfaces are:

* HistoryQueryExecutor executes history queries against the history database.
* PeerLedger represents the ledger on a peer and contains all transactions. Unlike the orderer's ledger, it records whether each transaction is valid.
* PeerLedgerProvider provides a handle to ledger instances.
* QueryExecutor executes queries against the ledger.
* TxSimulator simulates transaction execution against the latest world state during endorsement.
* ValidatedLedger exists only during the commit phase and contains transactions that have passed validation.
