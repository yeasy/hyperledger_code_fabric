### configtx\_util.go

> Source version: Fabric 1.4 and earlier

Provides common functions for configuration transactions.

#### computeFullConfig

Validates a configuration update transaction against the current channel configuration and returns the full configuration with the update applied.

#### retrievePersistedChannelConfig

Reads the saved channel configuration from the state database.

#### serialize and deserialize

Serialize and deserialize a channel configuration (common.Config).
