## Creating a Channel

> Source version: Fabric 1.4 and earlier, update pending

The main steps are:

* The client calls sendCreateChainTransaction() to check the specified configuration transaction file or use the default configuration. It constructs a configuration transaction to create an application channel, wraps it in an Envelope, and sets the channel header type to CONFIG_UPDATE.
* The client sends the configuration transaction to the ordering service.
* When the orderer receives the CONFIG_UPDATE message, it verifies that the specified channel does not already exist. It then begins creating the channel (see `orderer/configupdate/configupdate.go`) and constructs the application channel's genesis block.
    * The orderer first verifies that all organizations in the channel's Application configuration are listed in the Consortium configuration for the consortium creating the channel.
    * It then retrieves the orderer configuration from the system channel and creates the application channel configuration. It sets mod_policy as specified by the consortium in the system channel configuration.
    * Next, it updates the configuration it retrieved based on the contents of the CONFIG_UPDATE message. Every configuration change requires a version number update.
    * Finally, it creates a signed Proposal message with the header type ORDERER_TRANSACTION and sends it to the system channel to complete the creation of the application channel.
* The client retrieves the application channel's genesis block from the ordering service over a gRPC channel. The process is similar to that of the fetch command.
* The client writes the block it receives to the local file chainID + ".block". Nodes that need to join the channel will use this file later.
