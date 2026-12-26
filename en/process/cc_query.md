## Querying Chaincode

> Source version: Fabric v3.1.5

A query runs a proposal and reads the response. **It does not submit a transaction to the ordering service**, so it never changes the ledger. If the chaincode function writes data, the writes are discarded.

### Querying Through the Gateway

The client signs a proposal and calls `internal/pkg/gateway/evaluate.go#Server.Evaluate()`:

1. List the peers that have the chaincode installed. Peers of the Gateway's own organization come first, then those of other organizations, each sorted by ledger height from high to low. If the proposal contains transient data, only peers of its own organization are used by default.
2. Send the proposal to the first peer. If the peer is unavailable or fails itself, try the next one. An error returned by the chaincode goes straight to the client.
3. Return the result of the chaincode.

### Querying from the Command Line

```bash
peer chaincode query -C mychannel -n basic -c '{"Args":["ReadAsset","asset7"]}'
```

`internal/peer/chaincode/query.go` uses the same function as the invoke command, `ChaincodeInvokeOrQuery()`. When its `invoke` parameter is false, it does not assemble or submit a transaction. The command can connect to only one peer.

### How Reliable the Result Is

The result comes from a single peer, so note the following:

* **It may be out of date.** The peer may not have committed the latest blocks yet.
* **No other organization has confirmed it.** Connect to a peer you trust, usually one of your own organization.
* If you need a record of the query in the ledger, submit it as a transaction, as described in [Invoking Chaincode](cc_invoke.md).

To query blocks and transactions in the ledger, use the system chaincode `qscc`. `core/scc/qscc/query.go#LedgerQuerier.Invoke()` handles its functions, such as `GetChainInfo`, `GetBlockByNumber` and `GetTransactionByID`.

### Differences from Earlier Versions

* **v2.5:** The process is the same.
* **v1.4:** There is no Gateway service. The client sends the proposal directly to a peer.

For the full v1.4 analysis, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/cc_query.md).
