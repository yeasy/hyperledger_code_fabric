## How an Orderer Processes Ordered Messages

> Source version: Fabric 1.4 and earlier, update pending

Once Kafka has ordered the messages, the network has reached consensus on their order, and the messages are ready to commit. The orderer continuously retrieves ordered messages from Kafka and commits them. This includes assembling messages into blocks and updating the local ledger.

### Main Processing Loop

In Kafka mode, once the orderer starts, it calls the `processMessagesToBlocks() ([]uint64, error)` method of the `orderer/consensus/kafka.chainImpl` struct for each ledger. This method continuously retrieves and processes messages from the corresponding Kafka partition. It runs a for loop that consumes messages from the partition. When the conditions for cutting a block are met (a timeout expires or the message count or size reaches a preset threshold), it also sends a TimeToCut (TTC) message to the corresponding Kafka partition.

The following diagram shows the main processing logic.

![Orderer processMessagesToBlocks()](_images/orderer_processMessagesToBlocks.svg)

The following code shows the main implementation.

```go
// orderer/consensus/kafka/chain.go#chainImpl.processMessagesToBlocks()
for {
	select {
		case <-chain.haltChan: // The chain has failed. Exit.
		case kafkaErr := <-chain.channelConsumer.Errors(): // Error retrieving a Kafka message
			select {
				case <-chain.errorChan: // The connection is already closed. Do nothing.
				default: // For errors such as OffsetOutofRange, close errorChan. Otherwise, reconnect after a timeout.
			}
			select {
				case <-chain.errorChan: // The connection is still closed. Try sending a Connect message in the background to reconnect.
			}
		case <-topicPartitionSubscriptionResumed: // Stop the reconnect timer and resume consuming messages.
		case <-deliverSessionTimedOut: // The timer expired. Try reconnecting in the background.
		case in, ok := <-chain.channelConsumer.Messages(): // Main processing path: Process a Kafka message read successfully.
			switch msg.Type.(type) {
			case *ab.KafkaMessage_Connect: // Ignore Kafka connection messages.
			case *ab.KafkaMessage_TimeToCut: // TTC: Assemble the current batch of messages into a block.
			case *ab.KafkaMessage_Regular: // Main processing path: Handle Fabric messages, including normal transactions on application channels and configuration updates.
				chain.processRegular(msg.GetRegular(), in.Offset)
		case <-chain.timer: // Periodically send a TimeToCut message to Kafka.
	}
}
```

Aside from handling errors and timeouts, the loop's main task is to process messages successfully received from Kafka. These fall into three types:

* Connect messages: The producer sends a Connect message at startup to refresh its connection to Kafka. The orderer currently ignores these messages.
* Fabric transaction messages (Regular messages): The orderer processes these according to their contents. They include normal transaction messages and configuration messages.
* TimeToCut messages: Receipt of a TimeToCut message indicates that the orderer can now cut a block.

The orderer calls the appropriate method for each message type.

### Processing Fabric Transaction Messages

The orderer calls the `processRegular(regularMessage *ab.KafkaMessageRegular, receivedOffset int64) error` method of the chainImpl struct to process Fabric messages, including normal transaction messages and configuration messages.

The following diagram shows the main steps.

![Orderer processRegular()](_images/orderer_processRegular.svg)

The core of the method is shown below.

```go
// orderer/consensus/kafka/chain.go#chainImpl.processRegular()
func (chain *chainImpl) processRegular(regularMessage *ab.KafkaMessageRegular, receivedOffset int64) error {
	seq := chain.Sequence() // The latest configuration version
	env := &cb.Envelope{}
	proto.Unmarshal(regularMessage.Payload, env) // Decode the transaction envelope from the payload.

	// Compatibility mode
	if regularMessage.Class == ab.KafkaMessageRegular_UNKNOWN || !chain.SharedConfig().Capabilities().Resubmission() {
		chdr, err := utils.ChannelHeader(env) // Extract the channel header.
		class := chain.ClassifyMsg(chdr)
		switch class {
			case msgprocessor.ConfigMsg: // Configuration message
				chain.ProcessConfigMsg(env, chain.lastOriginalOffsetProcessed) // Validate the message. The checks differ for application and system chains.
				commitConfigMsg(env, chain.lastOriginalOffsetProcessed) // Cut a block and write it to the ledger. For ORDERER_TRANSACTION, create a new application channel ledger. For CONFIG, update the configuration.
			case msgprocessor.NormalMsg: // Normal message
				chain.ProcessNormalMsg(env) // Validate the message. The checks differ for application and system chains.
				commitNormalMsg(env, chain.lastOriginalOffsetProcessed) // Process the transaction message. If the conditions are met, cut a block and write it to the local ledger.
			case msgprocessor.ConfigUpdateMsg: // Configuration update message. Return an error.
		}
		return nil
	}

	// Compatibility mode disabled
	switch regularMessage.Class {
		case ab.KafkaMessageRegular_NORMAL: // Normal transaction message
			// Return immediately if this is a resubmitted message that has already been processed.
			if regularMessage.OriginalOffset != 0 {
				if regularMessage.OriginalOffset <= chain.lastOriginalOffsetProcessed {
					return nil
				}
			}

			if regularMessage.ConfigSeq < seq { // The message carries an outdated configuration version.
				chain.ProcessNormalMsg(env) // Validate the message. The checks differ for application and system chains.
				chain.order(env, configSeq, receivedOffset) // Resubmit the message for ordering with the new configuration version and offset.
				return nil
			}
			offset := regularMessage.OriginalOffset
			if offset == 0 {
				offset = chain.lastOriginalOffsetProcessed
			}
			commitNormalMsg(env, offset) // Process the transaction message. If the conditions are met, cut a block and write it to the local ledger.

		case ab.KafkaMessageRegular_CONFIG: // Configuration message with a channel header type of CONFIG, CONFIG_UPDATE, or ORDERER_TRANSACTION
			// If this is a resubmitted message
			if regularMessage.OriginalOffset != 0 {
				if regularMessage.OriginalOffset <= chain.lastOriginalOffsetProcessed { // Return immediately if the message has already been processed.
					return nil
				}
				if regularMessage.OriginalOffset == chain.lastResubmittedConfigOffset && regularMessage.ConfigSeq == seq {
					// The message was just resubmitted and needs no further resubmission. Unblock incoming messages.
					close(chain.doneReprocessingMsgInFlight)
				}
				// Update the offset of the most recently resubmitted message.
				if chain.lastResubmittedConfigOffset < regularMessage.OriginalOffset {
					chain.lastResubmittedConfigOffset = regularMessage.OriginalOffset
				}
			}

			if regularMessage.ConfigSeq < seq { // The message carries an outdated configuration version.
				chain.ProcessConfigMsg(env) // Validate the message. The checks differ for application and system chains.
				chain.configure(configEnv, configSeq, receivedOffset) // Resubmit the message for ordering with the new configuration version and offset.
				chain.lastResubmittedConfigOffset = receivedOffset // Update the latest offset.
				chain.doneReprocessingMsgInFlight = make(chan struct{}) // Block incoming messages until processing of the resubmitted message completes.
				return nil
			}

			commitConfigMsg(env, chain.lastOriginalOffsetProcessed) // Cut a block and write it to the ledger. For ORDERER_TRANSACTION, create a new application channel ledger. For CONFIG, update the configuration.
	}
}
```

#### Normal Transaction Messages

The orderer validates each normal transaction message by checking its offset and configuration version against the expected values. If the message passes these checks, the orderer passes it to the internal `commitNormalMsg(env)` method.

`commitNormalMsg(env)` adds the message to a local buffer and checks whether to cut a block by calling batches, pending := chain.BlockCutter().Ordered(message).

If no block needs to be cut, the method updates lastOriginalOffsetProcessed and returns. Otherwise, it attempts to reset the BatchTimeout timer and proceeds to cut a block.

To cut a block, the orderer primarily relies on two methods of the `orderer/common/multichannel.BlockWriter` struct, `CreateNextBlock(messages []*cb.Envelope) *cb.Block` and `WriteBlock(block *cb.Block, encodedMetadataValue []byte)`.

The `CreateNextBlock(messages []*cb.Envelope) *cb.Block` method is straightforward. It creates a block, serializes the supplied transaction envelopes directly into the `block.Data.Data[]` array, and builds the block header. The header includes the configuration sequence number, the hash of the previous block header, and the hash of the current block's data.

```go
// orderer/common/multichannel/blockwriter.go
func (bw *BlockWriter) CreateNextBlock(messages []*cb.Envelope) *cb.Block {
	previousBlockHash := bw.lastBlock.Header.Hash()

	data := &cb.BlockData{
		Data: make([][]byte, len(messages)),
	}

	var err error
	for i, msg := range messages {
		data.Data[i], err = proto.Marshal(msg)
		if err != nil {
			logger.Panicf("Could not marshal envelope: %s", err)
		}
	}

	block := cb.NewBlock(bw.lastBlock.Header.Number+1, previousBlockHash)
	block.Header.DataHash = data.Hash()
	block.Data = data

	return block
}
```

The `WriteBlock(block *cb.Block, encodedMetadataValue []byte)` method calls `commitBlock(encodedMetadataValue []byte)` to populate three metadata fields, ORDERER, SIGNATURES, and LAST_CONFIG. Finally, the orderer calls `common/ledger/blkstorage/fsblkstorage/blockfileMgr.addBlock(block *common.Block) error` to write the block to the local ledger file and update the index database. The index entries include the block number, block hash, a file pointer to the block, transaction offsets, and block metadata.

```go
// orderer/common/multichannel/blockwriter.go
func (bw *BlockWriter) WriteBlock(block *cb.Block, encodedMetadataValue []byte) {
	bw.committingBlock.Lock()
	bw.lastBlock = block

	go func() {
		defer bw.committingBlock.Unlock()
		bw.commitBlock(encodedMetadataValue)
	}()
}

// orderer/common/multichannel/blockwriter.go
func (bw *BlockWriter) commitBlock(encodedMetadataValue []byte) {
	// Set the orderer-related metadata field
	if encodedMetadataValue != nil {
		bw.lastBlock.Metadata.Metadata[cb.BlockMetadataIndex_ORDERER] = utils.MarshalOrPanic(&cb.Metadata{Value: encodedMetadataValue})
	}
	bw.addBlockSignature(bw.lastBlock)
	bw.addLastConfigSignature(bw.lastBlock)

	err := bw.support.Append(bw.lastBlock)
	if err != nil {
		logger.Panicf("[channel: %s] Could not append block: %s", bw.support.ChainID(), err)
	}
	logger.Debugf("[channel: %s] Wrote block %d", bw.support.ChainID(), bw.lastBlock.GetHeader().Number)
}
```

The ORDERER metadata includes:

* LastOffsetPersisted: The offset of the last message.
* LastOriginalOffsetProcessed: The latest original offset processed when the message is processed more than once.
* LastResubmittedConfigOffset: The offset of the last configuration message submitted.

#### Configuration Transaction Messages

The orderer first checks whether the configuration version in the message matches the current configuration version on the chain.

If the versions differ, the orderer updates the configuration, generates a new configuration envelope, and sends it back to the underlying consensus module, such as Kafka. It blocks new Broadcast messages until it finishes processing the resubmitted message. The following code illustrates this process.

```go
// orderer/consensus/kafka/chain.go
if regularMessage.ConfigSeq < seq { // The configuration version in the message is out of date.
	configEnv, configSeq, err := chain.ProcessConfigMsg(env)

	// For both messages that are ordered for the first time or re-ordered, we set original offset
	// to current received offset and re-order it.
	if err := chain.configure(configEnv, configSeq, receivedOffset); err != nil {
		return fmt.Errorf("error re-submitting config message because = %s", err)
	}

	chain.lastResubmittedConfigOffset = receivedOffset      // Keep track of last resubmitted message offset
	chain.doneReprocessingMsgInFlight = make(chan struct{}) // Create the channel to block ingress messages

	return nil
}
```

If the versions match, the orderer calls the internal `commitConfigMsg(env)` method to create a block from the envelope, as shown below.

```go
// orderer/consensus/kafka/chain.go
commitConfigMsg := func(message *cb.Envelope, newOffset int64) {
    batch := chain.BlockCutter().Cut() // Try to collect the transactions received so far into a batch.

    if batch != nil { // If any transactions have accumulated, assemble them into a block first.
        block := chain.CreateNextBlock(batch)
        metadata := utils.MarshalOrPanic(&ab.KafkaMetadata{
            LastOffsetPersisted:         receivedOffset - 1,
            LastOriginalOffsetProcessed: chain.lastOriginalOffsetProcessed,
            LastResubmittedConfigOffset: chain.lastResubmittedConfigOffset,
        })
        chain.WriteBlock(block, metadata)
        chain.lastCutBlockNumber++
    }

    chain.lastOriginalOffsetProcessed = newOffset
    block := chain.CreateNextBlock([]*cb.Envelope{message}) // Create a block for the configuration transaction.
    metadata := utils.MarshalOrPanic(&ab.KafkaMetadata{
        LastOffsetPersisted:         receivedOffset,
        LastOriginalOffsetProcessed: chain.lastOriginalOffsetProcessed,
        LastResubmittedConfigOffset: chain.lastResubmittedConfigOffset,
    })
    chain.WriteConfigBlock(block, metadata) // Append the block to the system chain.
    chain.lastCutBlockNumber++
    chain.timer = nil
}
```

Each configuration message requires a block of its own. If the orderer has already received normal transaction messages, it first assembles them into a block.

The orderer then calls two methods of the `BlockWriter` struct in the `orderer/common/multichannel` module. It calls `CreateNextBlock(messages []*cb.Envelope) *cb.Block` to assemble the block and `WriteConfigBlock(block *cb.Block, encodedMetadataValue []byte)` to update the ledger.

The `WriteConfigBlock()` method handles most of the work of parsing and processing the message. It either creates a new application channel or updates the configuration of an existing channel. The core logic is shown below.

```go
// orderer/common/multichannel/blockwriter.go
func (bw *BlockWriter) WriteConfigBlock(block *cb.Block, encodedMetadataValue []byte) {

	// Extract the configuration transaction envelope. Each block contains only one configuration transaction.
	ctx, err := utils.ExtractEnvelope(block, 0)

	// Decode the payload and channel header.
	payload, err := utils.UnmarshalPayload(ctx.Payload)
	chdr, err := utils.UnmarshalChannelHeader(payload.Header.ChannelHeader)

	// Perform the operation specified by the configuration transaction.
	switch chdr.Type { // After ordering, only ORDERER_TRANSACTION and CONFIG messages remain.
		case int32(cb.HeaderType_ORDERER_TRANSACTION): // Create an application channel.
			// Try to decode the configuration update message. Panic on failure.
			newChannelConfig, err := utils.UnmarshalEnvelope(payload.Data)
			// Create a local ledger and start the corresponding message polling loop by calling orderer/common/multichannel.Registrar.newChain(configtx *cb.Envelope).
			bw.registrar.newChain(newChannelConfig)
		case int32(cb.HeaderType_CONFIG): // Update the channel configuration.
			configEnvelope, err := configtx.UnmarshalConfigEnvelope(payload.Data)
			// Validate the configuration by calling common/configtx/validator.ValidatorImpl.Validate(configEnv *cb.ConfigEnvelope) error.
			err = bw.support.Validate(configEnvelope)
			// The configuration should be valid by the time the block is written. Panic on error.
			if err != nil {
			logger.Panicf("Told to write a config block with new config, but could not apply it: %s", err)
			}
			// Update the configuration.
			bundle, err := bw.support.CreateBundle(chdr.ChannelId, configEnvelope.Config)
			bw.support.Update(bundle)

	}

	// Write the block to the local ledger.
	bw.WriteBlock(block, encodedMetadataValue)
}
```

##### Creating an Application Channel
The orderer calls `orderer/common/multichannel/Registrar.newChain(configtx *cb.Envelope)` to create a local ledger and start the corresponding message polling loop.

This method first creates a ledger using the supplied configuration. It then initializes the ChainSupport data structure for the ledger. Finally, it calls cs.start() to start the channel's message processing service.

```go
func (r *Registrar) newChain(configtx *cb.Envelope) {
	ledgerResources := r.newLedgerResources(configtx)
	ledgerResources.Append(blockledger.CreateNextBlock(ledgerResources, []*cb.Envelope{configtx}))

	// Copy the map to allow concurrent reads from broadcast/deliver while the new chainSupport is
	newChains := make(map[string]*ChainSupport)
	for key, value := range r.chains {
		newChains[key] = value
	}

	// Retrieve the channel configuration and initialize the message processor, block writer, Kafka connector, and other data structures.
	cs := newChainSupport(r, ledgerResources, r.consenters, r.signer)
	chainID := ledgerResources.ConfigtxValidator().ChainID()

	logger.Infof("Created and starting new chain %s", chainID)

	newChains[string(chainID)] = cs

	// Start the polling thread to read and process messages from Kafka.
	cs.start()

	r.chains = newChains
}
```


##### Updating an Existing Channel's Configuration

The orderer first validates the configuration by calling `common/configtx/validator.ValidatorImpl.Validate(configEnv *cb.ConfigEnvelope) error`. The main checks are:

* The version number must be exactly 1 greater than the current version number.
* The initiator must have permission to make the requested update.
* The configuration update transaction must be well formed.
