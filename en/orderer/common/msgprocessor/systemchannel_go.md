#### systemchannel.go

> Source version: Fabric 1.4 and earlier

Implements the message processor for the system channel.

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

NewSystemChannel creates a message processor for the system channel.

CreateSystemChannelFilters creates a set of filters for the system channel. It adds the system channel filter to the filters used for standard channels.

#### ProcessNormalMsg

* Checks whether the message's channel ID is that of the system channel and returns an ErrChannelDoesNotExist error if it is not. Processors for standard channels are looked up by channel ID and need no such check. Messages with a nonexistent channel ID, however, all go to the system channel processor, so it must check the ID.
* Calls `s.StandardChannel.ProcessNormalMsg(msg)` to process the message.

#### ProcessConfigUpdateMsg

* If the message's channel ID is that of the system channel, it calls `s.StandardChannel.ProcessConfigUpdateMsg(envConfigUpdate)`.
* Otherwise, the message is a channel creation transaction. The processor generates the new channel's configuration from a template, applies and validates the configuration update, and produces a signed CONFIG message. It wraps that message in an ORDERER_TRANSACTION message on the system channel and signs it. Finally, it runs the filters on the result and returns it if it passes.

#### ProcessConfigMsg

Revalidates a configuration message according to the type in its channel header:

* CONFIG: The message updates the configuration of the system channel itself. The processor extracts the configuration update and calls `s.StandardChannel.ProcessConfigUpdateMsg(configEnvelope.LastUpdate)`.
* ORDERER_TRANSACTION: The message creates a channel. The processor extracts the configuration update from the inner message and calls `s.ProcessConfigUpdateMsg(configEnvelope.LastUpdate)`.
