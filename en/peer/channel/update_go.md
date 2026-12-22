### update.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer channel update` command.

The command handler, update, first calls InitCmdFactory for initialization. It then performs the following steps.

* Reads the configtx file.
* Calls UnmarshalEnvelope to decode the file contents into an envelope structure.
* Calls sanityCheckAndSignConfigTx to sign the envelope.
* Encodes the signed envelope.
* Calls broadcastClient.Send to request that the orderer apply the update.
