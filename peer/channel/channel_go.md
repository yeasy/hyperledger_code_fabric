### channel.go

> 源码版本：Fabric 1.4 及更早版本

`peer channel` 命令的入口，注册 7 个子命令。`AddFlags()` 添加 orderer 相关的公共参数。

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

各子命令都先调用 InitCmdFactory，按需创建客户端，保存在 ChannelCmdFactory 中。

```go
type ChannelCmdFactory struct {
	EndorserClient   pb.EndorserClient
	Signer           msp.SigningIdentity
	BroadcastClient  common.BroadcastClient
	DeliverClient    deliverClientIntf
	BroadcastFactory BroadcastClientFactory
}
```

* Signer：本地 MSP 的签名身份，总是创建；
* BroadcastFactory：创建 BroadcastClient 的函数，create 和 update 在发送交易前调用；
* EndorserClient：连接 Peer 的 endorser 服务，供 join、list 和 getinfo 使用；
* DeliverClient：获取区块。create、update 和指定了 `-o` 的 fetch 连接 orderer，未指定 `-o` 的 fetch 连接 Peer。
