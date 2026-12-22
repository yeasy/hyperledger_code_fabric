### ledger\_interface.go

> Source version: Fabric 1.4 and earlier

Defines the ledger interfaces.

The main ones are:

* PeerLedgerProvider creates, opens, and lists ledgers.
* PeerLedger is the peer-side ledger. There is one for each channel. Unlike the ledger on the orderer, it records the validation result of each transaction. It also provides methods to query state, simulate transactions, commit private data, and so on.
* QueryExecutor queries the world state and private data.
* HistoryQueryExecutor queries the past values of a key. The history database must be enabled.
* TxSimulator is used during endorsement. It simulates a transaction against the current ledger state and generates a read-write set. It has all the methods of QueryExecutor and adds write operations.
