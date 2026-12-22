### channel.go

> Source version: Fabric 1.4 and earlier

The entry point for `peer channel` commands.

Supports subcommands such as create\|fetch\|join\|list\|update\|signconfigtx\|getinfo.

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

All channel subcommands first call InitCmdFactory to perform the necessary initialization and create a ChannelCmdFactory tailored to the command's requirements.

```go
type ChannelCmdFactory struct {
    EndorserClient   pb.EndorserClient
    Signer           msp.SigningIdentity
    BroadcastClient  common.BroadcastClient
    DeliverClient    deliverClientIntf
    BroadcastFactory BroadcastClientFactory
}
```

InitCmdFactory calls GetDefaultSignerFnc to create the signer and sets BroadcastFactory, which provides a BroadcastClient. For join and list, it calls GetEndorserClientFnc to create an EndorserClient that communicates with the endorser. For create and fetch, it calls newDeliverClient to obtain a DeliverClient that communicates with the orderer.
