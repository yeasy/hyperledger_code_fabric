# peer

> Source version: Fabric 1.4 and earlier, update pending

The main command module.

In server mode, it supports the node subcommand. In command-line mode, it supports subcommands such as chaincode and channel.

In command-line mode, it maintains a ChaincodeCmdFactory struct.

```golang
type ChaincodeCmdFactory struct {
	EndorserClient  pb.EndorserClient
	Signer          msp.SigningIdentity
	BroadcastClient common.BroadcastClient
}
```

The fields serve the following purposes.

* EndorserClient is a gRPC channel for communicating with the address specified by `peer.address`.
* Signer is the default signing identity in LocalMSP.
* BroadcastClient is a gRPC channel connected to the orderer service specified by `-o`.
