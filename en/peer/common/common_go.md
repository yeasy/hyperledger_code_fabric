### common.go

> Source version: Fabric 1.4 and earlier

Defines shared variables and utility functions for the peer.

#### init

The module initializer sets up three function variables for creating clients that communicate with the orderer and for signing.

#### InitConfig

Initializes viper, the configuration management module.

#### InitCrypto

Initializes the peer's cryptographic capabilities.

#### SetBCCSPKeystorePath

Sets the path to the BCCSP key store.

#### GetDefaultSigner

Returns the default signing identity.

#### GetOrdererEndpointOfChain

Retrieves all orderer endpoints for the blockchain by invoking the cscc chaincode.

* Builds a ChaincodeInvocationSpec with the system chaincode cscc as the chaincode name.
* Creates and signs a proposal.
* Calls endorserClient.ProcessProposal to submit the proposal to the endorser for processing.

* Extracts the configuration block from the response and returns all orderer addresses in the block.



#### configFromEnv

Uses the supplied arguments to read settings from the configuration file through viper.
