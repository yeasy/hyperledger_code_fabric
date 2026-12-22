#### standardchannel.go

> 源码版本：Fabric 1.4 及更早版本

标准通道（应用通道）消息处理器的实现。

```go
// StandardChannelSupport includes the resources needed for the StandardChannel processor.
type StandardChannelSupport interface {
    // Sequence should return the current configSeq
    Sequence() uint64

    // ChainID returns the ChannelID
    ChainID() string

    // Signer returns the signer for this orderer
    Signer() crypto.LocalSigner

    // ProposeConfigUpdate takes in an Envelope of type CONFIG_UPDATE and produces a
    // ConfigEnvelope to be used as the Envelope Payload Data of a CONFIG message
    ProposeConfigUpdate(configtx *cb.Envelope) (*cb.ConfigEnvelope, error)

    OrdererConfig() (channelconfig.Orderer, bool)
}

// StandardChannel implements the Processor interface for standard extant channels
type StandardChannel struct {
    support           StandardChannelSupport
    filters           *RuleSet // Rules applicable to both normal and config messages
    maintenanceFilter Rule     // Rule applicable only to config messages
}
```

NewStandardChannel 创建一个标准通道的消息处理器。

CreateStandardChannelFilters 为标准通道创建一组过滤器，依次为空消息、消息大小、身份过期和签名过滤器。如果 Orderer 配置了 NoExpirationChecks，则不包含身份过期过滤器。

#### ClassifyMsg

根据通道头部中的类型对消息分类：CONFIG_UPDATE 为 ConfigUpdateMsg，CONFIG 和 ORDERER_TRANSACTION 为 ConfigMsg，其余为 NormalMsg。

#### ProcessNormalMsg

调用过滤器检查消息是否有效，返回检查时的配置序列号。通道处于共识迁移的维护状态时，拒绝普通消息。

#### ProcessConfigUpdateMsg

* 调用过滤器检查消息。
* 调用 `support.ProposeConfigUpdate(env)` 计算更新后的配置，封装为 CONFIG 类型的消息并签名。
* 对新消息再次调用过滤器，并用 maintenanceFilter 检查。

#### ProcessConfigMsg

用于重新校验配置消息。从 CONFIG 消息中取出 LastUpdate 字段保存的配置更新，再调用 ProcessConfigUpdateMsg 处理。
