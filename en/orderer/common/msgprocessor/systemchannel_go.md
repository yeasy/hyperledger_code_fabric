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

NewSystemChannel creates a standard message processor.

CreateSystemChannelFilters creates a set of filters for a regular blockchain (a non-system blockchain). The set includes expiration, message size, signature, and system channel filters.

#### ProcessNormalMsg

* Checks whether the message's channel ID matches the system channel ID and returns an error if they differ. The standard channel processor skips this check because the channelID determines which processor handles the message. The system channel processor, however, serves as a catch-all for messages that do not correspond to an existing channel, so it must check the channel ID here.
* Calls the standard channel processor's s.StandardChannel.ProcessNormalMsg\(msg\) method.

#### ProcessConfigUpdateMsg

* Checks whether the message's channel ID matches the system channel ID. If they match, it calls the standard channel configuration update handler, s.StandardChannel.ProcessConfigUpdateMsg\(envConfigUpdate\).
* If the channel IDs differ, the transaction must be a channel creation transaction. The processor creates the new channel configuration, validates the new configuration transaction, and signs the new channel configuration. It then wraps the signed message in a HeaderType\_ORDERER\_TRANSACTION message on the system channel, signs the resulting message, and returns it.

#### ProcessConfigMsg

* Parses the Envelope header to determine the message type.
* For HeaderType\_CONFIG, the configuration targets the system channel itself. The processor extracts the ConfigUpdate and calls the underlying standard channel method s.StandardChannel.ProcessConfigUpdateMsg\(configEnvelope.LastUpdate\).

* For HeaderType\_ORDERER\_TRANSACTION, the message requests channel creation. The processor extracts the ConfigUpdate and calls s.ProcessConfigUpdateMsg\(configEnvelope.LastUpdate\).
