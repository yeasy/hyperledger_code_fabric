## How a Peer Endorses a Proposal

> Source version: Fabric v3.1.5

A client sends a signed transaction proposal to an endorsing peer. The peer simulates the proposal, signs the result, and returns it to the client. **Endorsement does not change the ledger.** The world state is updated only after the transaction has been ordered and validated.

Endorsement starts at `core/endorser/endorser.go#Endorser.ProcessProposal()`. The following diagram shows the main steps.

![How a peer endorses a proposal](_images/endorser_ProcessProposal.svg)

### Receiving the Request

When the peer starts, `internal/peer/node/start.go` uses `core/handlers/auth/auth.go#ChainFilters()` to place the authentication filters in front of the `Endorser`, then registers the chain as a gRPC service. A request reaches the `Endorser` only after passing every filter.

The sample `core.yaml` enables three filters:

* `DefaultAuth` forwards the request without checking it.
* `ExpirationCheck` rejects clients whose certificates have expired.
* `TimeWindowCheck` rejects proposals whose timestamps differ too much from the peer's clock. `peer.authentication.timewindow` sets the limit, which is 15 minutes in the sample configuration.

### Checking the Proposal

`ProcessProposal()` first calls `core/endorser/msgvalidation.go#UnpackProposal()` to decode the proposal. This step extracts the channel header, signature header, chaincode name, and invocation arguments, then computes the proposal hash. Transient data is never written to the transaction, so the hash excludes it.

If the proposal names a channel, the peer verifies identities with that channel's MSP. Otherwise, it uses the local MSP.

`core/endorser/endorser.go#Endorser.preProcess()` then performs these checks:

* It calls `core/endorser/msgvalidation.go#UnpackedProposal.Validate()` to check the proposal itself:
    * The channel header type is `ENDORSER_TRANSACTION` or `CONFIG`, and the epoch is 0.
    * The nonce and creator are not empty.
    * The transaction ID equals SHA256(nonce + creator).
    * The creator's certificate is valid, and the signature over the proposal is correct.
* If the proposal names a channel, two more checks apply:
    * The transaction ID must not already exist in the ledger. This prevents duplicate submissions.
    * For application chaincode, the creator must satisfy the access control policy for the `peer/Propose` resource, which requires write access to the channel by default. Permissions for system chaincode are checked elsewhere.

### Simulating the Transaction

After the checks pass, `core/endorser/endorser.go#Endorser.ProcessProposalSuccessfullyOrError()` handles simulation and signing.

#### Obtaining a Transaction Simulator

If the proposal names a channel, the peer obtains a transaction simulator (TxSimulator) and a history query executor (HistoryQueryExecutor). All state reads and writes by the chaincode go through the simulator, which records writes only in the read-write set.

When creating a simulator, `core/ledger/kvledger/txmgmt/txmgr/lockbased_txmgr.go#LockBasedTxMgr.NewTxSimulator()` takes a read lock on `commitRWLock`. Updating the state database during a block commit requires the write lock. As a result, **a long simulation delays block commits**.

The system chaincodes `qscc` and `cscc` run without a simulator to avoid deadlocks.

#### Looking Up the Chaincode Definition

`core/chaincode/lifecycle/endorsement_info.go#ChaincodeEndorsementInfoSource.ChaincodeEndorsementInfo()` returns the information needed for endorsement: the version, the package ID, the endorsement plugin, and whether the chaincode must be initialized first.

Once the channel enables the `V2_0` application capability or a later one, the peer looks first for a definition in the new lifecycle, `_lifecycle`, and confirms that:

* The sequence number of the locally cached definition matches the ledger.
* The peer's organization has approved the definition.
* The corresponding chaincode package is installed on the peer.

If `_lifecycle` has no definition for the chaincode, or the channel has not enabled such a capability, the code still looks for a definition left by the legacy lifecycle, `lscc`. That lifecycle was removed in v3.0, so redeploy chaincode with `_lifecycle` before upgrading.

#### Running the Chaincode

`core/endorser/endorser.go#Endorser.simulateProposal()` uses `callChaincode()` to call `core/endorser/support.go#SupportImpl.Execute()`. That method applies decorators to the chaincode input, then passes it to `core/chaincode/chaincode_support.go#ChaincodeSupport.Execute()`:

1. `CheckInvocation()` determines which chaincode package to run. If the definition requires initialization, it also checks whether the current version has been initialized.
2. `Launch()` makes sure the chaincode is available. If it is not running, `core/chaincode/runtime_launcher.go#RuntimeLauncher.Launch()` builds it first. The peer connects to chaincode that runs as an external service. Otherwise, the peer starts the chaincode and waits for it to register.
3. `core/chaincode/handler.go#Handler.Execute()` sends the transaction to the chaincode and waits for the result. During execution, the chaincode reads and writes state over the same gRPC stream. `chaincode.executetimeout` limits the wait, which is 30 seconds in the sample configuration.

#### Collecting the Results

After the chaincode finishes, `simulateProposal()` retrieves the results from the simulator.

If the transaction wrote private data, the peer releases the simulator and calls `gossip/service/gossip_service.go#GossipService.DistributePrivateData()`. This method sends the private data to peers allowed by the collection policy and saves it in the local transient store. If this step fails, the peer does not endorse the transaction. The public read-write set contains only hashes of the private data.

Finally, `buildChaincodeInterest()` summarizes the chaincodes, private data collections, and key-level endorsement policies involved in the transaction. The response carries this summary in its `Interest` field, which the Gateway uses to determine which other organizations must endorse.

### Signing the Result

The peer combines the proposal hash, chaincode response, read-write set, chaincode event, and chaincode version into a ProposalResponsePayload. It then calls `core/endorser/plugin_endorser.go#PluginEndorser.EndorseWithPlugin()` to sign it.

The chaincode definition names the endorsement plugin. The default is `escc`, implemented by `core/handlers/endorsement/builtin/default_endorsement.go#DefaultEndorsement.Endorse()`. It signs the response payload concatenated with the endorsing peer's identity.

A client can assemble a transaction only when the endorsing peers return identical payloads. Chaincode must therefore produce deterministic results.

### Returning the Response

**A successful gRPC call does not mean the proposal was endorsed.** The client must also check the status code and the endorsement in the response.

| Case | gRPC error | Proposal response |
|---|---|---|
| A filter rejects the request, or the proposal cannot be decoded or fails a check | Yes | None |
| The channel does not exist, or simulation or signing fails | No | Status 500 and an error message |
| The chaincode returns a status of 500 or higher | No | Chaincode response and payload, no endorsement |
| The chaincode returns a status from 400 to 499 | No | Chaincode response only, no endorsement |
| No channel is named, and the chaincode returns a status below 500 | No | Chaincode response only, no endorsement |
| A channel is named, and the chaincode returns a status below 400 | No | Chaincode response, payload, and endorsement |

### Differences from Earlier Versions

* **v2.5:** In v2.5.17, the main endorsement flow is the same as in v3.1.5, but there is no `TimeWindowCheck` filter, and channels without the `V2_0` or a later application capability can still deploy chaincode through `lscc`.
* **v1.4:**
    * Chaincode definitions come only from `lscc`. There is no `_lifecycle`.
    * The proposal checks reject system chaincodes that do not allow external calls.
    * The peer compares the instantiation policy of application chaincode before simulation.
    * The response has no `Interest` field.

For the full v1.4 analysis, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/peer_endorse.md).
