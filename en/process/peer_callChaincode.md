## Chaincode Execution

> Source version: Fabric v3.1.5

An endorsing peer calls chaincode when it simulates a proposal. **The chaincode itself stores no state.** It sends every read and write back to the peer, which handles them through a transaction simulator.

This chapter starts at `core/endorser/endorser.go#Endorser.callChaincode()`. For the checks that come before, see [How a Peer Endorses a Proposal](peer_endorse.md). For startup, see [Chaincode Startup](chaincode_start.md).

### Sending the Transaction

The call passes through these functions:

1. `core/endorser/support.go#SupportImpl.Execute()` runs the decorators on the chaincode input.
2. `core/chaincode/chaincode_support.go#ChaincodeSupport.Invoke()` finds the chaincode package with `CheckInvocation()` and makes sure that the chaincode is running with `Launch()`.
3. `core/chaincode/handler.go#Handler.Execute()` creates a transaction context, sends the message to the chaincode and waits for the result.

The transaction context (`TransactionContext`) holds the transaction simulator, the history query executor and the proposal. It is identified by the channel ID and transaction ID, so one chaincode connection can process several transactions at the same time.

The message type is normally `TRANSACTION`, which calls `Invoke()` in the chaincode. If the chaincode definition requires initialization, the first call to each new version must set `IsInit` (`--isInit` on the command line). Its message type is `INIT`, which calls `Init()`.

### Handling Chaincode Requests

Except with the batch interfaces, the chaincode sends a message to the peer and waits for a response each time it reads or writes state. `HandleTransaction()` finds the transaction context and calls the matching function of `Handler`:

| Operation | Message type | Function |
|---|---|---|
| Read one key | `GET_STATE` | `HandleGetState()` |
| Read several keys | `GET_STATE_MULTIPLE` | `HandleGetStateMultipleKeys()` |
| Range query | `GET_STATE_BY_RANGE` | `HandleGetStateByRange()` |
| Rich query | `GET_QUERY_RESULT` | `HandleGetQueryResult()` |
| History query | `GET_HISTORY_FOR_KEY` | `HandleGetHistoryForKey()` |
| Write | `PUT_STATE` | `HandlePutState()` |
| Delete | `DEL_STATE` | `HandleDelState()` |
| Batch write | `WRITE_BATCH_STATE` | `HandleWriteBatch()` |
| Purge private data | `PURGE_PRIVATE_DATA` | `HandlePurgePrivateData()` |
| Call another chaincode | `INVOKE_CHAINCODE` | `HandleInvokeChaincode()` |

Keep these points in mind:

* **A transaction cannot read its own uncommitted writes.** `GetState()` always returns the committed value.
* Each transaction can have only one outstanding request at a time. Do not access state from several goroutines concurrently.
* Every read or write takes a network round trip. To access many keys, use the batch interfaces. After `StartWriteBatch()`, the chaincode collects writes locally and sends them together. `GetMultipleStates()` reads several keys in one request. If the matching switch in `chaincode.runtimeParams` is not on, requests are still sent one by one.
* Query results are returned in batches of at most 100 records. `ledger.state.totalQueryLimit` limits the total.

### Calling Another Chaincode

`HandleInvokeChaincode()` checks the caller's permission and runs the target chaincode on the same peer. The outcome depends on whether both chaincodes are on the same channel:

| | Same channel | Different channel |
|---|---|---|
| Transaction simulator | Shared with the caller | Created for the target channel |
| Writes | Part of the current transaction | **Discarded** |
| Reads | Versions are checked at commit | Not checked at commit |

On the same channel, if the called chaincode writes data, the transaction must also satisfy the endorsement policy of that chaincode. On the same channel or across channels, the endorsing peers must have the called chaincode installed. For a call to another channel, they must also have joined that channel.

Calls across channels are only suitable for queries.

### Returning the Result

When it finishes, the chaincode returns `COMPLETED` with its response and event. `Handler.Execute()` then returns and deletes the transaction context.

The following cases return an error, and the peer does not endorse:

* Execution takes longer than `chaincode.executetimeout`, which is 30 seconds in the sample configuration.
* The connection to the chaincode is lost.
* `Init()` returns an error.

An error status from `Invoke()` is not an execution error. It goes into the proposal response and is handled by the endorsement process.

A timeout only makes the peer stop waiting. **It does not stop the function that is running in the chaincode.** Avoid long computations and endless loops in chaincode.

### Differences from Earlier Versions

* **v2.5:** It has no batch reads or writes. Both were added in v3.1. In the chaincode, batch writes require `fabric-chaincode-go` v2.1.0 or later, and batch reads require v2.2.0 or later.
* **v1.4:** It cannot purge private data.

For the full v1.4 analysis, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/peer_callChaincode.md).
