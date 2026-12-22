### common.go

> Source version: Fabric 1.4 and earlier

Variables and functions shared by the `peer` subcommands.

#### init

Assigns default values to seven function variables. These functions create endorser, broadcast, and deliver clients, and get the signing identity, the orderer endpoints, and the client TLS certificate. Unit tests can replace the variables.

#### InitCmd

Initializes the configuration, logging, and local MSP before a subcommand runs. See [main.go](../main_go.md).

#### InitConfig

Finds and reads `core.yaml` through viper.

#### InitCrypto

Initializes BCCSP and loads the local MSP.

#### SetBCCSPKeystorePath

Converts `peer.BCCSP.SW.FileKeyStore.KeyStore` to an absolute path. A relative path is resolved against the directory that contains the configuration file.

#### GetDefaultSigner

Returns the default signing identity of the local MSP.

#### GetOrdererEndpointOfChain

Returns all orderer endpoints of the given channel.

* Builds a ChaincodeInvocationSpec that calls GetConfigBlock on the system chaincode cscc.
* Creates and signs a proposal.
* Calls `endorserClient.ProcessProposal()` to send the proposal to the peer.
* Extracts the configuration block from the response and returns the orderer addresses in the channel configuration.

#### configFromEnv

Reads client settings such as the address, TLS options, and connection timeout from viper, using the given prefix (`peer` or `orderer`). The connection timeout defaults to 3 seconds.
