### endorser.go

> Source version: Fabric 1.4 and earlier

Defines and implements the Endorser structure. The `peer node start` command calls `NewEndorserServer()` to create an Endorser when it starts the peer.

```go
// Endorser provides the Endorser service ProcessProposal
type Endorser struct {
	distributePrivateData privateDataDistributor
	s                     Support
	PlatformRegistry      *platforms.Registry
	PvtRWSetAssembler
	Metrics *EndorserMetrics
}
```

Its most important method is `func (e *Endorser) ProcessProposal(ctx context.Context, signedProp *pb.SignedProposal) (*pb.ProposalResponse, error)`. Clients call it over gRPC to have a signed transaction proposal endorsed.

Endorsement consists of three main steps.

* Check that the proposal is valid.
* Simulate the proposal. The chaincode runs against the current ledger state, and the results are recorded in a read-write set. The ledger is not changed.
* Endorse the proposal by signing the proposal contents and the execution results, and return the proposal response.

#### Main Steps in ProcessProposal()

The following figure shows the three stages: check, simulate, and endorse. Red marks the points that return an error or skip endorsement. A proposal without a channel is not endorsed either. The last stage decides whether to sign based on the channel ID and the response status.

![How ProcessProposal() works: check, simulate, endorse, and what is returned when a stage fails](../_images/core_endorser_Endorser_ProcessProposal.svg)

* Call `preProcess()` to check that the proposal is valid.
  * Call `ValidateProposalMessage()` to check the signed proposal. It checks that the channel header type is allowed, that the signature header contains the nonce and creator, that the creator's certificate is valid, that the signature is correct, and that the transaction ID was computed from the nonce and creator.
  * If the proposal calls a system chaincode (SCC), check that it may be called from outside. cscc, lscc, and qscc all may.
  * If the channel ID is not empty, check whether the ledger already has a transaction with the same ID.
  * If the channel ID is not empty and the proposal calls a user chaincode, check that the signer is allowed to submit proposals. By default, the signer must satisfy the channel's Writers policy. This check has nothing to do with the chaincode's endorsement policy.
* Simulate the proposal.
  * If the channel ID is not empty and the chaincode is not cscc or qscc, get a transaction simulator (TxSimulator) and a history query executor (HistoryQueryExecutor) from the ledger.
  * Call `SimulateProposal()` to execute the chaincode. If the status code is 500 or higher, return a failed ProposalResponse without endorsing it.
* Endorse the execution results.
  * If the channel ID is empty, no endorsement is needed, so return the execution result directly.
  * Otherwise, call `endorseProposal()`. If the status code is 400 or higher, the response has no endorsement.
  * Put the chaincode's result in the Response field of the ProposalResponse and return it.

#### The SimulateProposal Method

The main steps are as follows.

* Extract the ChaincodeInvocationSpec from the proposal. It contains the arguments for the chaincode.
* For a user chaincode, read the chaincode definition from the ledger and check that its instantiation policy matches the one in the locally installed package. This keeps anyone from bypassing the instantiation policy set in the package.
* Call `callChaincode()` to execute the chaincode and get the response and the chaincode event.
* Get the read-write set from the transaction simulator. If it includes private data, distribute that data through gossip to the peers that are allowed to have it. The response contains only its hashes.
* Return the chaincode definition, the response, the read-write set, and the chaincode event.

#### The endorseProposal Method

The main steps are as follows.

* Find the name of the endorsement plugin. System chaincode uses escc. User chaincode uses the name in its chaincode definition, which is also escc by default.
* Call `EndorseWithPlugin()` (see plugin\_endorser.go). If the status code of the response is 400 or higher, it returns the response without endorsing it.
* Otherwise, it builds a ProposalResponsePayload from the read-write set, chaincode event, response, and other data. The plugin signs it, which gives a ProposalResponse with an endorsement.

In 1.4.12, the peer calls the plugin directly to endorse a proposal. escc is no longer a system chaincode.

#### The callChaincode Method

Both system chaincode and user chaincode are executed through this method. The main steps are as follows.

* Call the `Execute()` method of Support. ChaincodeSupport sends the request to the chaincode for execution and starts the container first if the chaincode is not running.
* If the status code of the response is 400 or higher, return at once.
* To instantiate or upgrade a chaincode (a call to deploy or upgrade in lscc), also call `ExecuteLegacyInit()`, which starts the new chaincode and runs its `Init()` method. Both calls use the same transaction simulator, so their results are recorded in the same read-write set.
