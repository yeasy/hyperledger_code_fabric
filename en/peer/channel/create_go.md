### create.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer channel create` command.

The figure below shows the process. SUCCESS only means that the transaction was accepted for ordering. The client can fetch the genesis block only after the channel has been created.

![How peer channel create works: submit the transaction, create the channel, fetch the genesis block](../_images/channel_create.svg)

`create()` calls InitCmdFactory for initialization and then calls `executeCreate()`, which works as follows.

* The client calls `sendCreateChainTransaction()` to get the configuration transaction that creates the channel. If a transaction file is given with `-f`, it is read into an Envelope structure. Otherwise, the transaction is generated from the SampleSingleMSPChannel profile. Its type is CONFIG\_UPDATE, and its Payload.Data is a ConfigUpdateEnvelope structure.
* `sanityCheckAndSignConfigTx()` checks the transaction type and the channel ID and adds a signature by the local identity. A BroadcastClient then sends the transaction to the orderer.
* The orderer finds that the channel does not exist yet and handles the message as a channel creation request.
    * It checks that the consortium named in the transaction exists and that all organizations in the channel's Application configuration belong to it.
    * It builds a template for the new channel from the system channel configuration. The mod\_policy of the Application group comes from the consortium's ChannelCreationPolicy.
    * It applies the configuration update in the transaction to the template to get the full configuration of the new channel, and wraps it in a transaction of type ORDERER\_TRANSACTION.
    * It submits that transaction to the system channel for ordering. Once the transaction is ordered, the orderer creates the new channel and its genesis block.
* The client keeps asking the orderer for the genesis block until it succeeds or the time set by `--timeout` (10 seconds by default) runs out.
* The client writes the block to a local file, `<channelID>.block` by default. Peers that join the channel later need this file.
