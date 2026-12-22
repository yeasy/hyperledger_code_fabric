### channel.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer channel` command. It registers seven subcommands. `AddFlags()` adds the common orderer-related arguments.

```go
// Cmd returns the cobra command for Node
func Cmd(cf *ChannelCmdFactory) *cobra.Command {
	AddFlags(channelCmd)

	channelCmd.AddCommand(createCmd(cf))
	channelCmd.AddCommand(fetchCmd(cf))
	channelCmd.AddCommand(joinCmd(cf))
	channelCmd.AddCommand(listCmd(cf))
	channelCmd.AddCommand(updateCmd(cf))
	channelCmd.AddCommand(signconfigtxCmd(cf))
	channelCmd.AddCommand(getinfoCmd(cf))

	return channelCmd
}
```

#### InitCmdFactory

Each subcommand first calls InitCmdFactory, which creates the clients the command needs and stores them in a ChannelCmdFactory.

```go
type ChannelCmdFactory struct {
	EndorserClient   pb.EndorserClient
	Signer           msp.SigningIdentity
	BroadcastClient  common.BroadcastClient
	DeliverClient    deliverClientIntf
	BroadcastFactory BroadcastClientFactory
}
```

* Signer is the signing identity of the local MSP. It is always created.
* BroadcastFactory is a function that creates a BroadcastClient. create and update call it before sending a transaction.
* EndorserClient connects to the peer's endorser service. join, list, and getinfo use it.
* DeliverClient gets blocks. It connects to the orderer for create, update, and fetch with `-o`, and to the peer for fetch without `-o`.
