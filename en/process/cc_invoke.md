## Invoking Chaincode

> Source version: Fabric v3.1.5

Invoking chaincode creates a transaction that is endorsed, ordered and committed. Applications use the Gateway service for these steps. With `peer chaincode invoke`, the client performs them itself.

**Submitting a transaction to the ordering service does not mean that the invocation succeeded.** The client must wait for the commit and check the validation code.

### Invoking Through the Gateway

The Gateway is a gRPC service on the peer. `peer.gateway.enabled` controls it, and it is enabled by default. It also requires service discovery (`peer.discovery.enabled`). Applications use the `fabric-gateway` client library and need to connect to only one trusted peer.

The diagram follows a transaction from endorsement to commit. When `Submit()` returns, the transaction is not yet on the ledger.

![The Gateway handles endorsement, submission and commit status](_images/gateway_invoke.svg)

#### Endorsing

The client signs a proposal and calls `internal/pkg/gateway/endorse.go#Server.Endorse()`. If the client does not name the endorsing organizations, the Gateway chooses them:

1. `planFromFirstEndorser()` first runs the proposal on a peer of its own organization, or on a peer of another organization if no available peer of its own has the chaincode installed.
2. The `Interest` field in the response shows which chaincodes, private data collections and key-level endorsement policies are involved.
3. Service discovery returns combinations of peers that satisfy the policies, and the Gateway asks the remaining peers to endorse. If a peer fails, it tries another peer in the same group or another combination.

All peers must produce the same result. Once the Gateway has enough endorsements, it assembles the transaction and returns it to the client.

If the proposal contains transient data, the Gateway chooses only organizations that are allowed to receive it, so that the data does not leak. If its own organization has no available peer with the chaincode installed, or if endorsements from the allowed organizations alone cannot satisfy the endorsement policy, it returns an error and the client must name the organizations.

#### Submitting

The client signs the transaction and calls `internal/pkg/gateway/submit.go#Server.Submit()`. How it is sent depends on the consensus type:

* **Raft:** `submitNonBFT()` tries the orderers in random order. One acceptance is enough.
* **SmartBFT:** `submitBFT()` sends the transaction to all orderers. A quorum of them must accept it.

#### Waiting for the Commit

The client calls `internal/pkg/gateway/commitstatus.go#Server.CommitStatus()`, which waits until the block with the transaction is committed. The result contains the validation code and the block number.

`VALID` means the transaction passed validation. The peer applies the write set to the world state. A transaction with an empty write set is recorded on the ledger without changing the world state.

Handle other results according to the [validation code](peer_commit.md#common-validation-codes). For `MVCC_READ_CONFLICT`, for example, you can repeat the whole process, which creates a new transaction.

### Invoking from the Command Line

The [Go sample](cc_install.md) takes an asset ID, color, size, owner and appraised value. Use an ID that does not yet exist.

```bash
peer chaincode invoke -C mychannel -n basic -c '{"Args":["CreateAsset","asset7","blue","5","Alice","300"]}' -o orderer.example.com:7050 --peerAddresses peer0.org1.example.com:7051 --peerAddresses peer0.org2.example.com:9051 --waitForEvent
```

`internal/peer/chaincode/common.go#ChaincodeInvokeOrQuery()` performs these steps:

1. Create and sign a proposal.
2. `processProposals()` asks all peers given by `--peerAddresses` to endorse at the same time.
3. Confirm that the endorsed results match, then assemble and sign the transaction.
4. Send the transaction to an orderer.
5. With `--waitForEvent`, wait through the event service until all the given peers have committed the transaction, and check the validation code.

The command-line tool does not choose endorsing peers, so you must name enough organizations. **Without `--waitForEvent`, a success message only means that the orderer accepted the transaction.**

### Differences from Earlier Versions

* **v2.5:** The process is largely the same, but there is no submission path for SmartBFT. The Gateway was introduced in v2.4.
* **v1.4:** There is no Gateway service. The client SDK chooses the endorsing peers, collects endorsements and submits the transaction.

For the full v1.4 analysis, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/cc_invoke.md).
