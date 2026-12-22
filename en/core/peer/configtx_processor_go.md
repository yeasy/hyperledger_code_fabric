### configtx\_processor.go

> Source version: Fabric 1.4 and earlier

Implements a transaction processor that satisfies the `github.com/hyperledger/fabric/core/ledger/customtx/Processor` interface.

#### GenerateSimulationResults

This method belongs to the `github.com/hyperledger/fabric/core/ledger/customtx/Processor` interface. It first extracts the transaction type from the envelope, then dispatches the transaction by type. It handles only two transaction types:

* HeaderType\_CONFIG calls `processChannelConfigTx` to store the configuration in StateDb. If the transaction comes from the genesis block, it also stores the resource configuration seed.

* PEER\_RESOURCE\_UPDATE calls `processResourceConfigTxDuringInitialization`. During normal operation, this method validates the transaction against the current resource bindings, computes the full configuration, and stores it if the transaction is valid. If `initializingLedger` is `true`, it uses the latest configuration from StateDB to compute the full configuration.

#### processChannelConfigTx

* Saves the channel configuration to statedb.
* Checks whether the configuration transaction comes from the first block, the genesis block. If so, it stores the resource configuration seed.
