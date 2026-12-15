### signconfigtx.go

The entry point for the `peer channel` signconfigtx command.

The command handler, sign, first calls InitCmdFactory for initialization. It then signs the supplied configtx file in the following steps.

* Reads the configtx file.
* Calls UnmarshalEnvelope to decode the file contents into an envelope structure.

* Calls sanityCheckAndSignConfigTx to sign the envelope.
* Encodes the signed envelope.
* Writes the result back to the original file.
