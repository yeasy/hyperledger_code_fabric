#### registrar.go

> Source version: Fabric 1.4 and earlier

The Registrar struct manages all channels on an orderer.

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

The orderer calls this method at startup. It performs the following steps for each channel that already exists in the ledger:

1. Read the most recent configuration block and use it to create a ledger resources object.
2. Call newChainSupport() to create a ChainSupport struct. If the configuration contains consortium information (Consortiums), the channel is the system channel, and its message processor is replaced with SystemChannel. Otherwise, it is an application channel.
3. Call the start() method of ChainSupport to start the channel. The system channel starts after all other channels.

The method panics if it finds no system channel or more than one.
