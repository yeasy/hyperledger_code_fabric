#### blockcutter.go

> Source version: Fabric 1.4 and earlier

The block cutter groups messages into blocks based on their size and number. It is exposed through the Receiver interface.

```go
type Receiver interface {
    Ordered(msg *cb.Envelope) (messageBatches [][]*cb.Envelope, pending bool)

    Cut() []*cb.Envelope
}
```

#### NewReceiverImpl

Creates a Receiver instance, which serves as the block cutter.

#### Ordered

The caller passes in messages one at a time after ordering. The function uses BatchSize in the channel configuration to decide whether to cut a batch:

* If the message is larger than PreferredMaxBytes, it cuts the pending batch, if any, and then places the message in a batch of its own.
* Otherwise, if adding the message would push the total size of the pending messages over PreferredMaxBytes, it cuts the pending batch before adding the message.
* After adding the message, it cuts a batch if the number of pending messages has reached MaxMessageCount.

It returns the batches that were cut, two at most, and whether any messages are still pending.

#### Cut

Returns the pending batch and starts a new one. The consensus module calls this function when BatchTimeout expires.
