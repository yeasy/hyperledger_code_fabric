#### standardchannel.go

> Source version: Fabric 1.4 and earlier

Implements the message processor for standard (application) channels.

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

NewStandardChannel creates a message processor for a standard channel.

CreateStandardChannelFilters creates a set of filters for a standard channel: the empty message, message size, identity expiration, and signature filters, in that order. The identity expiration filter is omitted if NoExpirationChecks is set in the orderer configuration.

#### ClassifyMsg

Classifies the message by the type in its channel header. CONFIG_UPDATE maps to ConfigUpdateMsg, CONFIG and ORDERER_TRANSACTION map to ConfigMsg, and all other types map to NormalMsg.

#### ProcessNormalMsg

Runs the filters to check whether the message is valid and returns the configuration sequence number at the time of the check. Normal messages are rejected while the channel is in the maintenance state for a consensus migration.

#### ProcessConfigUpdateMsg

* Runs the filters to check the message.
* Calls `support.ProposeConfigUpdate(env)` to compute the updated configuration, then wraps it in a CONFIG message and signs it.
* Runs the filters again on the new message and checks it with maintenanceFilter.

#### ProcessConfigMsg

Revalidates a configuration message. It extracts the configuration update stored in the LastUpdate field of the CONFIG message and passes it to ProcessConfigUpdateMsg.
