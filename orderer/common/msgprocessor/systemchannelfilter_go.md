#### systemchannelfilter.go

> 源码版本：Fabric 1.4 及更早版本

系统通道过滤器的实现，用于检查创建通道的交易。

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

NewSystemChannelFilter 创建一个系统通道过滤器。

#### Apply

* 解析消息的 ChannelHeader，类型不是 ORDERER_TRANSACTION 时直接通过。
* 如果配置了最大通道数，且当前通道数超过该值，则返回错误。
* 如果系统通道处于共识迁移的维护状态，则返回错误。
* 取出内层的配置交易，调用 authorizeAndInspect 检查：根据模板重新计算新通道的配置，确认配置更新已获授权，结果与消息中的配置一致，且 Orderer 支持其要求的能力。
