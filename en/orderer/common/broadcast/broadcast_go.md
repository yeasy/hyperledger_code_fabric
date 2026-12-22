#### broadcast.go

> Source version: Fabric 1.4 and earlier

The `Broadcast(srv ab.AtomicBroadcast_BroadcastServer) error` method of the server struct in the `orderer.common.server` package handles Broadcast requests to the ordering service. It delegates most of the work to the `func (bh *handlerImpl) Handle(srv ab.AtomicBroadcast_BroadcastServer) error` method of the handlerImpl struct in the `orderer.common.broadcast` package.

The handlerImpl struct implements the core logic for processing Broadcast requests.

```go
type handlerImpl struct {
    sm ChannelSupportRegistrar
}

func (bh *handlerImpl) Handle(srv ab.AtomicBroadcast_BroadcastServer) error
```

The `Handle(srv ab.AtomicBroadcast_BroadcastServer) error` method loops over request messages from srv, reading and processing each one until the stream ends.

##### Parsing Messages

First, the handler parses the message to extract its header, determine whether it is a configuration message, and retrieve the appropriate processor.

```go
chdr, isConfig, processor, err := bh.sm.BroadcastChannelSupport(msg)
```

This call resolves to the `BroadcastChannelSupport(msg *cb.Envelope) (*cb.ChannelHeader, bool, broadcast.ChannelSupport, error)` method of the broadcastSupport struct in the orderer.common.server package. That method in turn calls the corresponding method of the Registrar struct in the orderer.common.multichannel package.

```go
func (r *Registrar) BroadcastChannelSupport(msg *cb.Envelope) (*cb.ChannelHeader, bool, *ChainSupport, error) {
    chdr, err := utils.ChannelHeader(msg)
    if err != nil {
        return nil, false, nil, fmt.Errorf("could not determine channel ID: %s", err)
    }

    cs, ok := r.chains[chdr.ChannelId] // Application and system channels
    if !ok {
        cs = r.systemChannel
    }

    isConfig := false
    switch cs.ClassifyMsg(chdr) {
    case msgprocessor.ConfigUpdateMsg:
        isConfig = true
    default:
    }

    return chdr, isConfig, cs, nil
}
```

The method extracts the channel header from the message envelope. It checks whether the header type is cb.HeaderType\_CONFIG\_UPDATE to determine whether the message is a configuration update. It looks up the corresponding ChainSupport struct in a map and uses it as the processor for the application or system channel.

The handler then processes normal messages and configuration messages differently based on the results. The following sections use the ChainSupport struct for an application channel as the processor.

##### Processing Nonconfiguration Messages

For nonconfiguration messages, the handler performs two main operations. It checks the message and adds it to the queue.

```go
configSeq, err := processor.ProcessNormalMsg(msg) // Check the message
processor.Order(msg, configSeq) // Enqueue the message
```

The message check resolves to the `ProcessNormalMsg(env *cb.Envelope) (configSeq uint64, err error)` method of the StandardChannel struct in the orderer.common.msgprocessor package, implemented as follows.

```go
func (s *StandardChannel) ProcessNormalMsg(env *cb.Envelope) (configSeq uint64, err error) {
    configSeq = s.support.Sequence() // Get the configuration sequence number via the corresponding method of configManager in the common.configtx package
    err = s.filters.Apply(env) // Apply the filters via the corresponding method of RuleSet in the orderer.common.msgprocessor package.
    return
}
```

The filters are initialized when the ChainSupport struct is created.

* For application channels, `CreateStandardChannelFilters(filterSupport channelconfig.Resources) *RuleSet` in the orderer.common.mspprocessor package sets up EmptyRejectRule, SizeFilter, and SigFilter (ChannelWriters role).
* For the system channel, `CreateSystemChannelFilters(chainCreator ChainCreator, ledgerResources channelconfig.Resources) *RuleSet` in the orderer.common.mspprocessor package sets up EmptyRejectRule, SizeFilter, SigFilter (ChannelWriters role), and SystemChannelFilter.

Depending on the consensus configuration, the enqueue operation calls a method in either the orderer.consensus.solo or the orderer.consensus.kafka package.

For Kafka, the call resolves to the corresponding method of the chainImpl struct. The method wraps the message in a `sarama.ProducerMessage` and sends it to the Kafka backend via enqueue.

```go
func (chain *chainImpl) Order(env *cb.Envelope, configSeq uint64) error {
    marshaledEnv, err := utils.Marshal(env)
    if err != nil {
        return fmt.Errorf("cannot enqueue, unable to marshal envelope because = %s", err)
    }
    if !chain.enqueue(newNormalMessage(marshaledEnv, configSeq)) {
        return fmt.Errorf("cannot enqueue")
    }
    return nil
}
```

##### Processing Configuration Messages

Processing configuration messages differs slightly from processing normal messages. The handler merges the configuration update into the current configuration and enqueues the result.

```go
config, configSeq, err := processor.ProcessConfigUpdateMsg(msg) // Merge the configuration update
processor.Configure(config, configSeq) // Enqueue the result
```

The merge operation resolves to the `ProcessConfigUpdateMsg(env *cb.Envelope) (configSeq uint64, err error)` method of the StandardChannel struct in the orderer.common.msgprocessor package. The method computes the merged configuration and returns it with the configuration sequence number, as shown below.

```go
func (s *StandardChannel) ProcessConfigUpdateMsg(env *cb.Envelope) (config *cb.Envelope, configSeq uint64, err error) {
    logger.Debugf("Processing config update message for channel %s", s.support.ChainID())

    seq := s.support.Sequence()
    err = s.filters.Apply(env)
    if err != nil {
        return nil, 0, err
    }

    configEnvelope, err := s.support.ProposeConfigUpdate(env)
    if err != nil {
        return nil, 0, err
    }

    config, err = utils.CreateSignedEnvelope(cb.HeaderType_CONFIG, s.support.ChainID(), s.support.Signer(), configEnvelope, msgVersion, epoch)
    if err != nil {
        return nil, 0, err
    }

    err = s.filters.Apply(config)
    if err != nil {
        return nil, 0, err
    }

    return config, seq, nil
}
```

Depending on the consensus configuration, the enqueue operation calls a method in either the orderer.consensus.solo or the orderer.consensus.kafka package.

For Kafka, the call resolves to the corresponding method of the chainImpl struct. The method wraps the message in a `sarama.ProducerMessage` and sends it to the Kafka backend via enqueue.

```go
func (chain *chainImpl) Configure(config *cb.Envelope, configSeq uint64) error {
    marshaledConfig, err := utils.Marshal(config)
    if err != nil {
        return fmt.Errorf("cannot enqueue, unable to marshal config because = %s", err)
    }
    if !chain.enqueue(newConfigMessage(marshaledConfig, configSeq)) {
        return fmt.Errorf("cannot enqueue")
    }
    return nil
}
```

##### Returning a Response

If processing succeeds, the handler sends a success response.

```go
err = srv.Send(&ab.BroadcastResponse{Status: cb.Status_SUCCESS})
```
