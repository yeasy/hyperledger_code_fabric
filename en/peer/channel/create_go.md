### create.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer channel create` command.

![peer channel create](../_images/channel_create.png)

The command calls create, which first calls InitCmdFactory for initialization and then calls executeCreate.

executeCreate performs the following steps.

* The client calls sendCreateChainTransaction, which checks the specified configuration transaction file or uses the default configuration to build a configuration transaction that creates an application channel. It wraps the transaction in an Envelope and sets the type to CONFIG_UPDATE.
* The client sends the configuration transaction to the ordering service.
* When the orderer receives the CONFIG_UPDATE message, it verifies that the specified channel does not already exist. It then begins creating the channel and builds its genesis block.
    * The orderer first verifies that all organizations in the channel's Application configuration belong to the Consortium specified for channel creation.
    * It then retrieves the Orderer configuration from the system channel and creates the application channel configuration. The corresponding mod_policy comes from the consortium definition in the system channel configuration.
    * Next, it updates the configuration based on the contents of the CONFIG_UPDATE message. Every configuration item that changes must have its version number updated.
    * Finally, it submits the transaction to the system channel to complete the creation of the application channel.
* The client retrieves the application channel's genesis block from the orderer.
* The client writes the block to the local file chainID + ".block". Peers that join the channel later will use this file.


sendCreateChainTransaction checks whether a tx file was supplied. If so, it reads the file directly into an Envelope structure. Otherwise, it creates an Envelope using default values. It then sends the Envelope to the orderer.

The Payload.Data field of the Envelope contains a ConfigUpdateEnvelope structure.
