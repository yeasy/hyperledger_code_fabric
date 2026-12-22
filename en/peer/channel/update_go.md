### update.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer channel update` command.

The handler, `update()`, calls InitCmdFactory for initialization and then does the following.

* It reads the configuration update transaction file given with `-f` and decodes it into an Envelope structure with `UnmarshalEnvelope()`.
* It calls `sanityCheckAndSignConfigTx()` to check the transaction and append a signature.
* It calls `broadcastClient.Send()` to send the transaction to the orderer.
