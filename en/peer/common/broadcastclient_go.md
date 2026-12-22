### broadcastclient.go

> Source version: Fabric 1.4 and earlier

Defines and implements the BroadcastClient interface that endorsers use to send transactions to orderers.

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

Creates an implementation of the BroadcastClient interface to communicate with the orderer.

* NewOrdererClientFromEnv uses the orderer configuration file to create an RPC client that communicates with the orderer over gRPC. It then constructs an orderclient instance.

* Calls the Broadcast method of orderclient to obtain an AtomicBroadcast\_BroadcastClient instance.



#### getAck

broadcastClient calls the Recv method of AtomicBroadcast\_BroadcastClient to receive an acknowledgment.

#### Send

broadcastClient calls the Send method of AtomicBroadcast\_BroadcastClient to send data, then calls Recv to receive an acknowledgment.

#### Close

broadcastClient calls the CloseSend method of AtomicBroadcast\_BroadcastClient to close the sending side of the stream.
