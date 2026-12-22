#### systemchannel.go

> 源码版本：Fabric 1.4 及更早版本

系统通道消息处理器的实现。

```go
// ChannelConfigTemplator can be used to generate config templates.
type ChannelConfigTemplator interface {
    // NewChannelConfig creates a new template configuration manager.
    NewChannelConfig(env *cb.Envelope) (channelconfig.Resources, error)
}

// SystemChannel implements the Processor interface for the system channel.
type SystemChannel struct {
    *StandardChannel
    templator ChannelConfigTemplator
}
```

NewSystemChannel 创建一个系统通道的消息处理器。

CreateSystemChannelFilters 为系统通道创建一组过滤器，在标准通道过滤器的基础上增加了系统通道过滤器。

#### ProcessNormalMsg

* 检查消息的通道 ID 是否为系统通道，不是则返回 ErrChannelDoesNotExist 错误。标准通道的处理器是按通道 ID 查找的，无需这项检查；通道 ID 不存在的消息则都会交给系统通道处理器，因此必须检查。
* 调用 `s.StandardChannel.ProcessNormalMsg(msg)` 处理。

#### ProcessConfigUpdateMsg

* 如果消息的通道 ID 为系统通道，则调用 `s.StandardChannel.ProcessConfigUpdateMsg(envConfigUpdate)` 处理。
* 否则，该消息是创建通道的交易。先根据模板生成新通道的配置，应用并校验其中的配置更新，得到签名的 CONFIG 消息；再将其封装为系统通道上的 ORDERER_TRANSACTION 消息并签名；最后调用过滤器检查，通过后返回。

#### ProcessConfigMsg

用于重新校验配置消息，根据通道头部中的类型分别处理：

* CONFIG：更新的是系统通道自身的配置。取出其中的配置更新，调用 `s.StandardChannel.ProcessConfigUpdateMsg(configEnvelope.LastUpdate)` 处理。
* ORDERER_TRANSACTION：创建通道的消息。取出内层的配置更新，调用 `s.ProcessConfigUpdateMsg(configEnvelope.LastUpdate)` 处理。
