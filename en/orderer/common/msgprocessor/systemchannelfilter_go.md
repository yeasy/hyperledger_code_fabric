#### systemchannelfilter.go

> Source version: Fabric 1.4 and earlier

Implements the system channel filter.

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

The filter processes messages as follows.

* Extracts the ChannelHeader from the message header. If the type is not HeaderType\_ORDERER\_TRANSACTION, the filter skips all further checks.
* Retrieves the current channel count and the maximum number of channels the orderer supports. It returns an error if the count exceeds the limit.
* Extracts the configuration from the envelope payload and calls authorizeAndInspect to authorize the channel and inject the configuration.
