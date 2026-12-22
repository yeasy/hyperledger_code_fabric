#### systemchannelfilter.go

> Source version: Fabric 1.4 and earlier

Implements the system channel filter, which checks channel creation transactions.

```go
// ChainCreator defines the methods necessary to simulate channel creation.
type ChainCreator interface {
	// NewChannelConfig returns a template config for a new channel.
	NewChannelConfig(envConfigUpdate *cb.Envelope) (channelconfig.Resources, error)

	// CreateBundle parses the config into resources
	CreateBundle(channelID string, config *cb.Config) (channelconfig.Resources, error)

	// ChannelsCount returns the count of channels which currently exist.
	ChannelsCount() int
}

// LimitedSupport defines the subset of the channel resources required by the systemchannel filter.
type LimitedSupport interface {
	OrdererConfig() (channelconfig.Orderer, bool)
}

// SystemChainFilter implements the filter.Rule interface.
type SystemChainFilter struct {
	cc      ChainCreator
	support LimitedSupport
}
```

NewSystemChannelFilter creates a system channel filter.

#### Apply

* Parses the ChannelHeader of the message. If the type is not ORDERER_TRANSACTION, the message passes without further checks.
* Returns an error if a maximum number of channels is configured and the current count exceeds it.
* Returns an error if the system channel is in the maintenance state for a consensus migration.
* Extracts the inner configuration transaction and calls authorizeAndInspect. That function recomputes the new channel's configuration from the template and verifies that the configuration update is authorized, that the result matches the configuration in the message, and that the orderer supports the required capabilities.
