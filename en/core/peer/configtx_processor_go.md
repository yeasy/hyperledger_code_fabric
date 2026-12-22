### configtx\_processor.go

> Source version: Fabric 1.4 and earlier

Implements the Processor interface in the core/ledger/customtx package. It processes configuration transactions when a block is committed.

#### GenerateSimulationResults

Implements the method of the Processor interface. It gets the transaction type from the envelope and handles only the CONFIG type, for which it calls `processChannelConfigTx()`. It returns an error for any other type.

#### processChannelConfigTx

Gets the full channel configuration from the transaction, serializes it, and writes it to the transaction simulator. It is saved to the state database when the block is committed. The namespace is an empty string, and the key is `resourcesconfigtx.CHANNEL_CONFIG_KEY`.
