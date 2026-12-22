### deliverevents.go

> Source version: Fabric 1.4 and earlier

Implements the peer's deliver service, which sends blocks to clients.

```go
type server struct {
	dh                    *deliver.Handler
	policyCheckerProvider PolicyCheckerProvider
}
```

A request gives the first and last blocks to send. The server uses deliver.Handler to read the blocks from the ledger in order and send them to the client. By default, it waits if a requested block does not exist yet.

#### NewDeliverEventsServer

Creates the deliver service. It is called when `peer node start` starts the peer.

#### Deliver

Sends full blocks. By default, the requester must satisfy the channel's Readers policy.

#### DeliverFiltered

Sends filtered blocks. They contain only transaction IDs, transaction types, validation results, and chaincode events without their payloads. Clients use them to check whether a transaction has been committed. By default, the requester must also satisfy the channel's Readers policy.
