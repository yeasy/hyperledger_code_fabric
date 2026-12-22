#### standardchannel.go

> Source version: Fabric 1.4 and earlier

Implements the message processor for standard channels.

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
}

// StandardChannel implements the Processor interface for standard extant channels
type StandardChannel struct {
    support StandardChannelSupport
    filters *RuleSet
}
```

NewStandardChannel creates a standard message processor.

CreateStandardChannelFilters creates a set of filters for a regular blockchain (a non-system blockchain). The set includes expiration, message size, and signature filters.

#### ClassifyMsg

Inspects the message to determine its type.

#### ProcessNormalMsg

Checks whether the message is valid under the current configuration.

#### ProcessConfigUpdateMsg

First, the processor runs the filters to validate the message. It then calls the channel's support.ProposeConfigUpdate\(env\) to process the message. Finally, it signs the message and runs the filters again.

#### ProcessConfigMsg

Follows the same steps as ProcessConfigUpdateMsg.
