### configtx\_util.go

> Source version: Fabric 1.4 and earlier

Provides common functions for configuration transactions.

#### validateAndApplyResourceConfig

Verifies that `RealCyCopFigTX` has no read-write conflicts with the current resource configuration. It then applies the changes in the transaction to the current configuration to prepare the full configuration.

Finally, it sets the full configuration.

#### extractFullConfigFromSeedTx

Extracts the seed resource configuration from the configuration transaction in the genesis block.

#### computeFullConfig

Computes the full resource configuration from the current resource configuration and the changes in the transaction.

#### retrievePersistedResourceConfig

Retrieves the persisted resource configuration from StateDB.

#### retrievePersistedChannelConfig

Retrieves the persisted channel configuration from StateDB.
