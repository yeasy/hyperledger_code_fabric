### signconfigtx.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer channel signconfigtx` command.

The handler, `sign()`, calls InitCmdFactory for initialization and then signs the configuration update transaction file given with `-f` as follows. It connects to neither the peer nor the orderer.

* It reads the file and decodes it into an Envelope structure with `UnmarshalEnvelope()`.
* It calls `sanityCheckAndSignConfigTx()` to check the transaction and append a signature by the local identity.
* It encodes the result and writes it back to the original file.
