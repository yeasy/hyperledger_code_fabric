### broadcastclient.go

> Source version: Fabric 1.4 and earlier

Defines and implements the BroadcastClient interface that the `peer` command uses to send transactions to an orderer.

```go
type BroadcastClient interface {
	//Send data to orderer
	Send(env *cb.Envelope) error
	Close() error
}

type broadcastClient struct {
	client ab.AtomicBroadcast_BroadcastClient
}
```

#### GetBroadcastClient

Creates a BroadcastClient instance for communicating with the orderer.

* `NewOrdererClientFromEnv()` creates an OrdererClient from the orderer settings.
* The OrdererClient's `Broadcast()` method opens the gRPC stream.

#### getAck

Reads the acknowledgment from the stream and returns an error if the status is not SUCCESS.

#### Send

Sends the envelope on the stream, then calls `getAck()` to wait for the acknowledgment.

#### Close

Calls `CloseSend()` to close the sending side of the stream.
