## How an Orderer Handles Deliver Requests

> Source version: Fabric 1.4 and earlier, update pending

With Deliver, a client retrieves data (such as the contents of a specific block) from the ordering service over gRPC.

When an orderer receives a request, the `Deliver(srv ab.AtomicBroadcast_DeliverServer) error` method of the server struct in the `orderer.common.server` package handles it first. This method then calls the `Handle(srv ab.AtomicBroadcast_DeliverServer) error` method of the deliverServer struct in the `orderer.common.deliver` package.

The deliverServer struct plays a central role in processing Deliver requests.

```go
type deliverServer struct {
	sm SupportManager
}

func (ds *deliverServer) Handle(srv ab.AtomicBroadcast_DeliverServer) error
```

### Overview

The following figure shows the overall process.

![How an orderer processes a Deliver request](_images/orderer_common_deliver.png)

The `Handle(srv ab.AtomicBroadcast_DeliverServer) error` method runs a loop that reads and processes request messages from srv until the stream ends.

The following excerpt shows the two main steps: extracting the message and processing it.

```go
for {
	envelope, err := srv.Recv() // Extract an Envelope message from the request
	ds.deliverBlocks(srv, envelope) // Process the message and send a response. This is the core operation.
}
```

The `deliverBlocks(srv ab.AtomicBroadcast_DeliverServer, envelope *cb.Envelope)` method handles each request in four steps: parse the message, validate it, send the blocks, and return a response.

The following sections examine each step.

### Parsing the Message

First, the orderer extracts the payload (Payload) from the request's Envelope struct, then extracts the channel header from the payload. It uses the channel header to look up the corresponding local chain struct and retrieves the latest configuration sequence number.

```go
// Extract the payload
payload, err := utils.UnmarshalPayload(envelope.Payload)

// Extract the channel header
chdr, err := utils.UnmarshalChannelHeader(payload.Header.ChannelHeader)

// Get the chain struct by calling the corresponding method of the Registrar struct in the orderer.common.multichannel package
chain, ok := ds.sm.GetChain(chdr.ChannelId)

// Get the current configuration sequence number
lastConfigSequence := chain.Sequence()
```

### Validating the Request

The orderer checks the requester's permissions and validates the seekInfo data.

First, it checks whether the requester has read access to the channel.

```go
sf := msgprocessor.NewSigFilter(policies.ChannelReaders, chain.PolicyManager())
if err := sf.Apply(envelope); err != nil {
	logger.Warningf("[channel: %s] Received unauthorized deliver request from %s: %s", chdr.ChannelId, addr, err)
	return sendStatusReply(srv, cb.Status_FORBIDDEN)
}
```

Next, the orderer parses the seekInfo struct from the payload.data field of the Envelope struct and validates it.

```go
proto.Unmarshal(payload.Data, seekInfo)
chain.Reader().Iterator(seekInfo.Start)

// Check the range in seekInfo
cursor, number := chain.Reader().Iterator(seekInfo.Start)
switch stop := seekInfo.Stop.Type.(type) {
case *ab.SeekPosition_Oldest: // Stop at the oldest block
	stopNum = number
case *ab.SeekPosition_Newest: // Stop at the newest block
	stopNum = chain.Reader().Height() - 1
case *ab.SeekPosition_Specified: // Stop at the specified block
	stopNum = stop.Specified.Number
	if stopNum < number {
		logger.Warningf("[channel: %s] Received invalid seekInfo message from %s: start number %d greater than stop number %d", chdr.ChannelId, addr, number, stopNum)
		return sendStatusReply(srv, cb.Status_BAD_REQUEST)
	}
}
```

### Sending Blocks

The orderer reads blocks from the local ledger one at a time, from the specified start block through the stop block, and sends the data for each block.

The following excerpt shows the core logic.

```go
for {
	block, status := cursor.Next() // Get the block
	sendBlockReply(srv, block) // Send the block
	if stopNum == block.Header.Number {
		break
	}
}
```


### Returning a Response

If processing succeeds, the orderer returns a success response.

```go
sendStatusReply(srv, cb.Status_SUCCESS)
```
