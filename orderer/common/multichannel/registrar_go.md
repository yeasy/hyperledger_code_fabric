#### registrar.go

> 源码版本：Fabric 1.4 及更早版本

Registrar 结构管理 Orderer 上的所有通道。

```go
// Registrar serves as a point of access and control for the individual channel resources.
type Registrar struct {
	lock               sync.RWMutex
	chains             map[string]*ChainSupport
	config             localconfig.TopLevel
	consenters         map[string]consensus.Consenter
	ledgerFactory      blockledger.Factory
	signer             crypto.LocalSigner
	blockcutterMetrics *blockcutter.Metrics
	systemChannelID    string
	systemChannel      *ChainSupport
	templator          msgprocessor.ChannelConfigTemplator
	callbacks          []channelconfig.BundleActor
}
```

#### Initialize

Orderer 启动时调用，对账本中已有的每个通道执行以下步骤：

1. 读取最近的配置区块，据此创建账本资源对象。
2. 调用 newChainSupport() 创建 ChainSupport 结构。如果配置中包含联盟（Consortiums）信息，说明是系统通道，将其消息处理器替换为 SystemChannel；否则为应用通道。
3. 调用 ChainSupport 的 start() 方法启动通道。系统通道在其他通道之后启动。

如果没有找到系统通道，或找到多个系统通道，则 panic。
