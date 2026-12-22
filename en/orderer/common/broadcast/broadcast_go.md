#### broadcast.go

> Source version: Fabric 1.4 and earlier

The `Broadcast(srv ab.AtomicBroadcast_BroadcastServer) error` method of the server struct in the `orderer/common/server` package receives Broadcast requests to the orderer. It calls the Handle method of the Handler struct in this package.

```go
type Handler struct {
	SupportRegistrar ChannelSupportRegistrar
	Metrics          *Metrics
}

func (bh *Handler) Handle(srv ab.AtomicBroadcast_BroadcastServer) error
```

The Handle method reads messages from srv in a loop, calls the ProcessMessage method for each one, and returns a response. The loop ends when the client finishes sending or an error occurs. If the status of a response is not SUCCESS, the handler sends that response and stops.

ProcessMessage works as follows.

##### Parsing Messages

First, it parses the message to obtain the channel header, whether the message is a configuration update, and the appropriate processor.

```go
chdr, isConfig, processor, err := bh.SupportRegistrar.BroadcastChannelSupport(msg)
```

This call ends up in the method of the same name on the Registrar struct in the `orderer/common/multichannel` package.

```go
func (r *Registrar) BroadcastChannelSupport(msg *cb.Envelope) (*cb.ChannelHeader, bool, *ChainSupport, error) {
	chdr, err := utils.ChannelHeader(msg)
	if err != nil {
		return nil, false, nil, fmt.Errorf("could not determine channel ID: %s", err)
	}

	cs := r.GetChain(chdr.ChannelId)
	// New channel creation
	if cs == nil {
		cs = r.systemChannel
	}

	isConfig := false
	switch cs.ClassifyMsg(chdr) {
	case msgprocessor.ConfigUpdateMsg:
		isConfig = true
	case msgprocessor.ConfigMsg:
		return chdr, false, nil, errors.New("message is of type that cannot be processed directly")
	default:
	}

	return chdr, isConfig, cs, nil
}
```

The method looks up the ChainSupport struct by channel ID and uses it as the processor. If the channel does not exist, as when a channel is being created, it uses the system channel's ChainSupport. Messages of type CONFIG_UPDATE are processed as configuration updates. Messages of type CONFIG and ORDERER_TRANSACTION cannot be submitted directly and result in an error.

Normal messages and configuration updates are then processed differently. The following sections use an application channel as an example.

##### Processing Normal Messages

A normal message goes through three steps: it is checked, the handler waits for the consensus module to be ready, and the message is submitted for ordering.

```go
configSeq, err := processor.ProcessNormalMsg(msg)
err = processor.WaitReady()
err = processor.Order(msg, configSeq)
```

The [StandardChannel](../msgprocessor/standardchannel_go.md) struct implements ProcessNormalMsg, which runs each filter in turn. The signature filter requires the message's signature to satisfy the channel's Writers policy. If the message passes, the method returns the current configuration sequence number.

The consensus module used by the channel (solo, kafka, or etcdraft) implements Order. In the kafka module, for example, the chainImpl struct wraps the message and the configuration sequence number in a KafkaMessage and sends it to the Kafka cluster through the enqueue method.

```go
func (chain *chainImpl) order(env *cb.Envelope, configSeq uint64, originalOffset int64) error {
	marshaledEnv, err := utils.Marshal(env)
	if err != nil {
		return errors.Errorf("cannot enqueue, unable to marshal envelope: %s", err)
	}
	if !chain.enqueue(newNormalMessage(marshaledEnv, configSeq, originalOffset)) {
		return errors.Errorf("cannot enqueue")
	}
	return nil
}
```

##### Processing Configuration Updates

For a configuration update, the handler first generates a new configuration message from the current configuration and then submits it for ordering.

```go
config, configSeq, err := processor.ProcessConfigUpdateMsg(msg)
err = processor.WaitReady()
err = processor.Configure(config, configSeq)
```

[StandardChannel](../msgprocessor/standardchannel_go.md) also implements ProcessConfigUpdateMsg, which returns a signed CONFIG message and the configuration sequence number. Configure works like Order, except that it wraps the message in a KafkaMessage of the configuration type.

##### Returning a Response

The handler returns SUCCESS once the message has been submitted to the consensus module. At that point, the message has not yet been written to a block. If processing fails, the handler returns one of the following statuses with an error message:

* BAD_REQUEST: The message cannot be parsed or fails a check.
* NOT_FOUND: The channel does not exist.
* FORBIDDEN: The signature does not satisfy the policy.
* SERVICE_UNAVAILABLE: The consensus module is not ready or fails to accept the message, or the channel is in the maintenance state for a consensus migration.
