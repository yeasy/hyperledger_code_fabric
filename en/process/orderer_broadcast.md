## How an Orderer Handles Broadcast Requests

> Source version: Fabric 1.4 and earlier, update pending

With Broadcast, a client sends a request message (such as an endorsed transaction) to the ordering service over gRPC. The orderer validates the message locally, converts it into a message for queuing, and sends it to the consensus backend (such as Kafka).

Broadcast requests to an orderer include requests to instantiate or invoke chaincode and to create or update a channel.

The `Broadcast(srv ab.AtomicBroadcast_BroadcastServer) error` method of the server struct in the `orderer.common.server` package handles incoming client requests first. Its main task is to call the `Handle(srv ab.AtomicBroadcast_BroadcastServer) error` method of the handlerImpl struct in the `orderer.common.broadcast` package.

The handlerImpl struct plays a central role throughout request processing on the orderer.

```go
type handlerImpl struct {
	sm ChannelSupportRegistrar
}

func (bh *handlerImpl) Handle(srv ab.AtomicBroadcast_BroadcastServer) error
```

### Overview

The following figure shows how an orderer processes a Broadcast request.

![How an orderer processes a Broadcast request](_images/orderer_common_broadcast.png)

The `Handle(srv ab.AtomicBroadcast_BroadcastServer) error` method runs a loop that reads and processes request messages from srv until the stream ends. Each iteration has three main steps: parse the message, process it as a configuration or nonconfiguration message, and return a response.

The following excerpt shows the core logic (in `orderer/common/broadcast/broadcast.go#handlerImpl.Handle()`):

```go
for {
	msg, error := srv.Recv() // Extract an Envelope message from the request

	// Parse the message: determine whether it is a configuration message and look up the local ledger by the channel ID in the channel header. If no local ledger exists (as when creating an application channel), the system channel handles the message.
	chdr, isConfig, processor, err := bh.sm.BroadcastChannelSupport(msg)
	// Check whether a previously resubmitted message is blocking processing
	processor.WaitReady()

	// Have the corresponding channel process the message
	if !isConfig { // Normal message
		configSeq, err := processor.ProcessNormalMsg(msg) // Validate the message
		processor.Order(msg, configSeq) // Enqueue the message
	} else { // Configuration message, currently limited to CONFIG_UPDATE, such as requests to create or update a channel or retrieve a configuration block
		config, configSeq, err := processor.ProcessConfigUpdateMsg(msg) // Merge the configuration update
		processor.Configure(config, configSeq) // Enqueue the message: send it to Kafka after processing
	}

	srv.Send(&ab.BroadcastResponse{Status: cb.Status_SUCCESS}) // Return a response
}
```

The three steps are:

* Parse the message. Determine whether it is a configuration message and which channel should process it. For requests to create an application channel, the system channel serves as the processor.
* Process the message. The selected channel handles the message as either a normal message or a configuration message.
* Return a response to the requester.

The following sections examine each step.

### Parsing the Message

First, the orderer parses the message to extract the channel header, determine whether the message is a configuration message, and identify the corresponding processor (the chain struct).

```go
chdr, isConfig, processor, err := bh.sm.BroadcastChannelSupport(msg)
```

This call resolves to the `BroadcastChannelSupport(msg *cb.Envelope) (*cb.ChannelHeader, bool, broadcast.ChannelSupport, error)` method of the broadcastSupport struct in the orderer.common.server package. That method in turn calls the corresponding method of the Registrar struct in the orderer.common.multichannel package.

```go
// orderer/common/multichannel/registrar.go
func (r *Registrar) BroadcastChannelSupport(msg *cb.Envelope) (*cb.ChannelHeader, bool, *ChainSupport, error) {
	chdr, err := utils.ChannelHeader(msg)
	if err != nil {
		return nil, false, nil, fmt.Errorf("could not determine channel ID: %s", err)
	}

	cs, ok := r.chains[chdr.ChannelId] // Application channel or system channel
	if !ok {
		cs = r.systemChannel // Default to the system channel if the lookup fails. For example, when the orderer receives a request to create an application channel, it has no local struct for that channel yet.
	}

	isConfig := false
	switch cs.ClassifyMsg(chdr) { // Only CONFIG_UPDATE returns ConfigUpdateMsg
	case msgprocessor.ConfigUpdateMsg: // CONFIG_UPDATE messages include requests to create or update a channel, retrieve a configuration block, and so on
		isConfig = true
	default:
	}

	return chdr, isConfig, cs, nil
}
```

The method extracts the channel header from the message envelope. It checks whether the type in the channel header is cb.HeaderType_CONFIG_UPDATE to determine whether the message is a configuration message. It then looks up the corresponding ChainSupport struct for the application channel or system channel in a map and uses it as the processor.

The orderer uses the parsing results to process normal messages and configuration messages differently.

The following sections focus on the common case of an application channel unless otherwise noted.

### Processing Normal Transaction Messages

For a normal transaction message, the orderer performs two main operations: it checks the message format and enqueues the message.

```go
configSeq, err := processor.ProcessNormalMsg(msg) // Validate the message
processor.Order(msg, configSeq) // Enqueue the message
```

#### Checking the Message Format

The validation call resolves to the `ProcessNormalMsg(env *cb.Envelope) (configSeq uint64, err error)` method of the StandardChannel/SystemChannel struct in the orderer.common.msgprocessor package. The following code shows the implementation for an application channel.

```go
// orderer/common/msgprocessor/standardchannel.go
func (s *StandardChannel) ProcessNormalMsg(env *cb.Envelope) (configSeq uint64, err error) {
	configSeq = s.support.Sequence() // Get the configuration sequence number by calling the corresponding method of the configManager struct in the common.configtx package
	err = s.filters.Apply(env) // Apply the filters using the corresponding method of the RuleSet struct in the orderer.common.msgprocessor package.
	return
}
```

The filters are initialized when the ChainSupport struct is created:

* Application channel: The `CreateStandardChannelFilters(filterSupport channelconfig.Resources) *RuleSet` method in the orderer.common.mspprocessor package sets up EmptyRejectRule, SizeFilter, and SigFilter (for the ChannelWriters role).
* System channel: The `CreateSystemChannelFilters(chainCreator ChainCreator, ledgerResources channelconfig.Resources) *RuleSet` method in the orderer.common.mspprocessor package sets up EmptyRejectRule, SizeFilter, SigFilter (for the ChannelWriters role), and SystemChannelFilter.

#### Enqueuing the Message

Depending on the consensus configuration, the enqueue operation resolves to a method in the orderer.consensus.solo or orderer.consensus.kafka package.

For Kafka, the call resolves to the corresponding method of the chainImpl struct. This method wraps the message in a `sarama.ProducerMessage` and sends it to the Kafka backend through the enqueue method.

```go
// orderer/consensus/kafka/chain.go#chainImpl.Order(）
func (chain *chainImpl) Order(env *cb.Envelope, configSeq uint64) error {
	return chain.order(env, configSeq, int64(0))
}

func (chain *chainImpl) order(env *cb.Envelope, configSeq uint64, originalOffset int64) error {
	marshaledEnv, err := utils.Marshal(env)
	if err != nil {
		return fmt.Errorf("cannot enqueue, unable to marshal envelope because = %s", err)
	}
	if !chain.enqueue(newNormalMessage(marshaledEnv, configSeq, originalOffset)) {
		return fmt.Errorf("cannot enqueue")
	}
	return nil
}
```

### Processing Configuration Transaction Messages

Configuration transaction messages are of type CONFIG_UPDATE and include requests to create or update a channel, retrieve a configuration block, and so on. Processing differs slightly from normal message processing and involves two operations: merging the configuration update and enqueuing the message.

#### Merging the Configuration Update

The two main steps are:

```go
config, configSeq, err := processor.ProcessConfigUpdateMsg(msg) // Merge the configuration update to generate a new configuration envelope
processor.Configure(config, configSeq) // Enqueue the resulting configuration envelope by sending it to the backend queue (such as Kafka)
```

The call that merges the configuration update resolves to the `ProcessConfigUpdateMsg(env *cb.Envelope) (configSeq uint64, err error)` method of the `StandardChannel/SystemChannel` struct in the `orderer.common.msgprocessor` package. This method computes the merged configuration and the configuration sequence number.

The following code shows the implementation for an application channel.

```go
// orderer/common/msgprocessor/standardchannel.go
func (s *StandardChannel) ProcessConfigUpdateMsg(env *cb.Envelope) (config *cb.Envelope, configSeq uint64, err error) {
	logger.Debugf("Processing config update message for channel %s", s.support.ChainID())

	seq := s.support.Sequence() // Get the current configuration version number
	err = s.filters.Apply(env) // Check whether the requester has permission to update the configuration
	if err != nil {
		return nil, 0, err
	}

	// Generate a configuration envelope from the incoming configuration update transaction. Config holds the updated configuration map, and LastUpdate holds the incoming configuration update transaction.
	// This ultimately calls `ValidatorImpl.ProposeConfigUpdate()` in the `common/configtx` package.
	configEnvelope, err := s.support.ProposeConfigUpdate(env)
	if err != nil {
		return nil, 0, err
	}

	// Generate a signed configuration envelope with channel header type HeaderType_CONFIG. The ordered message will therefore have type CONFIG instead of CONFIG_UPDATE.
	config, err = utils.CreateSignedEnvelope(cb.HeaderType_CONFIG, s.support.ChainID(), s.support.Signer(), configEnvelope, msgVersion, epoch)
	if err != nil {
		return nil, 0, err
	}

	err = s.filters.Apply(config) // Validate the resulting configuration message
	if err != nil {
		return nil, 0, err
	}

	return config, seq, nil
}
```

The system channel calls the corresponding method of the standard channel struct to process ordinary configuration updates. It also handles requests to create application channels.

```go
// orderer/common/msgprocessor/systemchannel.go
func (s *SystemChannel) ProcessConfigUpdateMsg(envConfigUpdate *cb.Envelope) (config *cb.Envelope, configSeq uint64, err error) {
	channelID, err := utils.ChannelID(envConfigUpdate)
	if channelID == s.support.ChainID() { // Process updates to the system channel configuration just as for a standard channel
		return s.StandardChannel.ProcessConfigUpdateMsg(envConfigUpdate)
	}

	// Get the latest configuration from the system channel
	// orderer/common/msgprocessor/systemchannel.go#DefaultTemplator.NewChannelConfig()
	bundle, err := s.templator.NewChannelConfig(envConfigUpdate)

	// Merge the configuration update from the client's envelope to create a ConfigEnvelope
	newChannelConfigEnv, err := bundle.ConfigtxValidator().ProposeConfigUpdate(envConfigUpdate)

	// Create a new signed envelope with newChannelConfigEnv in Payload.Data
	newChannelEnvConfig, err := utils.CreateSignedEnvelope(cb.HeaderType_CONFIG, channelID, s.support.Signer(), newChannelConfigEnv, msgVersion, epoch)

	// Wrap the request to create an application channel in an ORDERER_TRANSACTION message
	wrappedOrdererTransaction, err := utils.CreateSignedEnvelope(cb.HeaderType_ORDERER_TRANSACTION, s.support.ChainID(), s.support.Signer(), newChannelEnvConfig, msgVersion, epoch)

	s.StandardChannel.filters.Apply(wrappedOrdererTransaction) // Validate the configuration again

	// Return the signed outer envelope
	return wrappedOrdererTransaction, s.support.Sequence(), nil
}
```

#### Enqueuing the Message

Depending on the consensus configuration, the enqueue operation resolves to a method in the `orderer.consensus.solo` or `orderer.consensus.kafka` package.

For Kafka, the call resolves to the `Configure(config *cb.Envelope, configSeq uint64)` method of the `chainImpl` struct. This method calls `configure(config *cb.Envelope, configSeq uint64, originalOffset int64)`, which wraps the message in a `KafkaMessage_Regular` and sends it to the Kafka backend through the enqueue method.

```go
// orderer/consensus/kafka/chain.go
func (chain *chainImpl) configure(config *cb.Envelope, configSeq uint64, originalOffset int64) error {
	marshaledConfig, err := utils.Marshal(config)
	if err != nil {
		return fmt.Errorf("cannot enqueue, unable to marshal config because %s", err)
	}

	// Wrap the configuration in a `KafkaMessageRegular_CONFIG` message and send it to Kafka through the producer
	if !chain.enqueue(newConfigMessage(marshaledConfig, configSeq, originalOffset)) {
		return fmt.Errorf("cannot enqueue")
	}
	return nil
}
```

Wrapping the configuration in a `KafkaMessageRegular_CONFIG` message is straightforward.

```go
// orderer/consensus/kafka/chain.go
func newConfigMessage(config []byte, configSeq uint64, originalOffset int64) *ab.KafkaMessage {
	return &ab.KafkaMessage{
		Type: &ab.KafkaMessage_Regular{
			Regular: &ab.KafkaMessageRegular{
				Payload:        config,
				ConfigSeq:      configSeq,
				Class:          ab.KafkaMessageRegular_CONFIG,
				OriginalOffset: originalOffset,
			},
		},
	}
}
```

Once consensus is complete (primarily ordering in this case), the orderer retrieves the `KafkaMessageRegular_CONFIG` message from Kafka, parses it, and processes it. For details, see [How an Orderer Processes Ordered Messages](orderer_consume_msg.md).

### Returning a Response

If processing succeeds, the orderer returns a success response.

```go
srv.Send(&ab.BroadcastResponse{Status: cb.Status_SUCCESS})
```
