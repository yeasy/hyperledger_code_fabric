### deliverevents.go

> Source version: Fabric 1.4 and earlier

Handles ledger-related deliver events.

```go
type server struct {
	dh                    deliver.Handler
	policyCheckerProvider PolicyCheckerProvider
}
```

The `server` struct implements the deliver event server. It uses a deliver handler to broadcast messages.

#### NewDeliverEventsServer

Creates a deliver event service during peer initialization when the `peer node start` command starts the peer. The service delivers blocks and filtered block events.

#### DeliverFiltered

Streams blocks to the client after they are committed to the ledger. This method primarily handles filtered block events.

#### Deliver

Streams blocks to the client after they are committed to the ledger. This method primarily handles block delivery.
