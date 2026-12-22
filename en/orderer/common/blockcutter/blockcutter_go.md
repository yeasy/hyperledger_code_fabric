#### blockcutter.go

> Source version: Fabric 1.4 and earlier

The block cutter groups incoming messages into blocks based on message size. It implements the Receiver interface.

```go
type Receiver interface {
    Ordered(msg *cb.Envelope) (messageBatches [][]*cb.Envelope, pending bool)

    Cut() []*cb.Envelope
}
```

#### NewReceiverImpl

Creates a Receiver instance, which serves as the block cutter.

#### Ordered

The caller invokes this function for each message in the order received. The function compares the message size with r.sharedConfigManager.BatchSize\(\).PreferredMaxBytes and cuts a block if the message exceeds that limit. It also cuts a block if adding the message to the pending batch would exceed the limit, that is, if r.pendingBatchSizeBytes+messageSizeBytes&gt;r.sharedConfigManager.BatchSize\(\).PreferredMaxBytes. It then returns the resulting message batches, one per block.

#### Cut

Cuts the pending batch of messages into a block.
