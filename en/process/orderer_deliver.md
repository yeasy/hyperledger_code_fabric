## How an Orderer Handles Deliver Requests

> Source version: Fabric v3.1.5

Peers and clients pull blocks through `Deliver`. `SeekInfo` in the request sets the start and stop positions, and the orderer returns the blocks in order. The stop position can be a block that does not exist yet, so **a single request can keep receiving new blocks**.

`server.Deliver()` in `orderer/common/server/server.go` sets up the access check and passes the stream to `common/deliver/deliver.go#Handler.Handle()`. That function reads requests one at a time and processes each with `Handler.deliverBlocks()`, as the diagram shows. The peer event service uses the same code. In the diagram, the steps on the left run once per request, and those on the right run once per block.

![How one Deliver request is handled](_images/orderer_common_deliver.svg)

### Checking the Request

`parseEnvelope()` decodes the request and `validateChannelHeader()` checks the channel header:

* The timestamp must be within `General.Authentication.TimeWindow` of the node's clock. The sample value is 15 minutes.
* With mutual TLS, the certificate hash in the header must match the client's TLS certificate. This stops anyone who intercepts the request from replaying it.

The orderer then finds the channel and decodes `SeekInfo`. It rejects the request if the consensus module has failed, for example when a Raft cluster of three or more nodes has no leader. Requests with `ErrorResponse` set to `BEST_EFFORT` are exempt and can still read existing blocks.

### Checking Access

`NewSessionAC()` creates an access control object for the request. `Evaluate()` checks that the signer satisfies the `/Channel/Readers` policy. In maintenance mode, the policy is `/Channel/Orderer/Readers` instead, so ordinary peers cannot pull blocks.

**The orderer calls `Evaluate()` again before it sends each block.** It stops at once if the signer's certificate expires or a config update removes the signer's access.

### Sending Blocks

The orderer creates a ledger iterator from the start position in `SeekInfo` and determines the last block. These are the main fields of `SeekInfo`.

| Field | Values | Purpose |
|---|---|---|
| `Start`, `Stop` | `Oldest`, `Newest`, `Specified` | The range of blocks. Both are required. `Start` can also be `NextCommit`, which starts from the next block |
| `Behavior` | `BLOCK_UNTIL_READY`, `FAIL_IF_NOT_READY` | If a block does not exist, wait or return `NOT_FOUND`. A start position beyond the next block always returns `NOT_FOUND` |
| `ErrorResponse` | `STRICT`, `BEST_EFFORT` | If the consensus module fails, stop or continue |
| `ContentType` | `BLOCK`, `HEADER_WITH_SIG` | Send full blocks, or only headers and metadata |

It then reads and sends blocks one at a time up to the stop position.

`HEADER_WITH_SIG` is used on SmartBFT channels. A peer receives full blocks from one orderer, and headers with signatures from the others. It can then detect that the first orderer is withholding blocks. Config blocks are always sent in full, because the receiver needs them to update its verification rules.

### Returning the Result

After sending every requested block, the orderer returns `SUCCESS` and waits for the next request on the stream. Any other status ends the stream.

| Status | Cause |
|---|---|
| `SUCCESS` | All blocks were sent |
| `BAD_REQUEST` | The request is malformed, the timestamp is out of range, the certificate hash does not match, or the range is invalid |
| `FORBIDDEN` | The signer has no read access, or lost it while blocks were being sent |
| `NOT_FOUND` | The channel does not exist, this node is only a follower, or the block does not exist yet |
| `SERVICE_UNAVAILABLE` | The consensus module has failed, or the ledger cannot be read |

### Differences from Earlier Versions

* **v2.5:** There is no `HEADER_WITH_SIG`. Only full blocks can be sent.
* **v1.4:** The process is largely the same, and only full blocks can be sent.

For the full v1.4 analysis, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/orderer_deliver.md).
