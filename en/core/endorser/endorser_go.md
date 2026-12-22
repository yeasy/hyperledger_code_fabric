### endorser.go

> Source version: Fabric 1.4 and earlier

This file defines the Endorser struct and implements its functionality.

The peer node start command triggers a call to NewEndorserServer, which creates the Endorser service.

```go
// Endorser provides the Endorser service ProcessProposal
type Endorser struct {
    policyChecker policy.PolicyChecker
}
```

The struct's main method is `func (e *Endorser) ProcessProposal(ctx context.Context, signedProp *pb.SignedProposal) (*pb.ProposalResponse, error)`. Clients call it remotely over gRPC to submit signed transaction proposals for endorsement.

Endorsement consists of three main steps:

* Validate the proposal.
* Simulate proposal execution. Start the chaincode container, take a temporary snapshot of the latest version of the world state, execute the chaincode against that snapshot, and record the results in a read-write set.
* Endorse the proposal by signing the proposal contents and the read-write set, then return the proposal response.

#### Main Steps in ProcessProposal\(\)

The following figure shows the main steps.

![Endorser ProcessProposal flow](../_images/core_endorser_Endorser_ProcessProposal.png)

* Validate the proposal.
  * Call ValidateProposalMessage\(\) to check the format of the signed proposal. Verify that the channel header has a valid type, that the signature header contains the nonce and creator data, and that the signature field passes validation. The creator must have a valid certificate, and the signature must be correct.
  * For system chaincode (SCC), verify that it is one of the three SCCs that allow external calls: cscc, lscc, or qscc.
  * If chainID is nonempty, retrieve the ledger for the corresponding chain and verify that the TxID is unique, meaning the transaction has never appeared on the ledger.
  * For user chaincode, check the access control list (ACL). Under the endorsement policy specified by the chaincode, the proposal signer must have write access to the specified channel. The check ultimately calls code in common/cauthdsl, which supports policies that require a particular member's signature or a minimum number of valid signatures.
* Simulate proposal execution.
  * If chainID is nonempty, obtain a transaction simulator (TxSimulator) and a history query executor (HistoryQueryExecutor) from the corresponding ledger. Add historyqueryexecutor to the key-value store in Context.
  * If chainID is nonempty, call simulateProposal\(\) to obtain the simulation results and check the status of the returned response. If the status is 500 or higher, create and return a ProposalResponse indicating failure.
* Endorse the proposal.
  * If chainID is nonempty, call endorseProposal\(\) to have the ESCC endorse the simulation results obtained earlier. Once endorseProposal\(\) returns a ProposalResponse, check the status of the response returned by simulateProposal. If the status is at or above the error threshold of 400, indicating rejection by the endorsing peer, return the ProposalResponse and a chaincodeError. The endorseProposal method checks the status of the chaincode execution result. The simulateProposal method does not.
  * Assign response.Payload to ProposalResponse.Response.Payload because the response returned by simulateProposal contains the result of the chaincode invocation.
  * Return the ProposalResponse message.

#### The simulateProposal Method

The main steps are as follows:

* Extract the ChaincodeInvocationSpec from the proposal. It contains the path, name, and version of the chaincode to invoke, along with the invocation arguments.
* Check the ESCC and VSCC. This check is actually unnecessary here.
* For user chaincode, verify that the instantiation policy in the proposal matches the one obtained from the LSCC. This prevents unauthorized instantiation on other channels.
* Call callChaincode\(\) to execute the proposal and obtain response and ccevent.
  * Call ExecuteChaincode\(\), which primarily calls Execute\(\). The context struct passes the transaction simulator and history query executor to subsequent methods.
  * Execute\(\) calls theChaincodeSupport.Launch\(\) to start the chaincode container. Launch\(\) creates and starts the container.
  * Execute\(\) then calls theChaincodeSupport.Execute\(\) to send a message to the chaincode container and execute the corresponding contract.
* Call GetTxSimulationResults\(\) on transactionSimulator to obtain the transaction's read-write set, simResult.
* Return the chaincode data ChaincodeData from the LSCC, the response response, the transaction's read-write set simResult, and the chaincode event information ccevent.

#### The endorseProposal Method

The main steps are as follows:

* Get the name of the endorsement chaincode specified by the invoked chaincode.
* Invoke the endorsement chaincode through callChaincode\(\) and obtain response. Invoking the ESCC also produces simulation results, but the ESCC cannot endorse its own simulation results. It must endorse the results produced by the chaincode originally invoked.
* Check whether response.Status is at or above the error threshold of 400. If so, assign response to proposalResponse.Response and return proposalResponse.
* Decode response.Payload as a ProposalResponse and return it.

#### The callChaincode Method

Both system and user chaincode use this method. The main steps are as follows:

* If the transaction simulator is non-nil, add it to the key-value store in Context.
* Determine whether the invoked chaincode is system chaincode. Create a CCContext containing the channel name, chaincode name, version number, transaction ID, SCC flag, signed Prop, and Prop.
* Call ExecuteChaincode\(\) in core/chaincode/chaincodeexec.go to obtain response and the event ccevent. Chaincode deployment and upgrades require an additional step. Create a ChaincodeDeploymentSpec and call Execute again. This second call performs the actual deployment or upgrade. The first call passes the TxSimulator to the LSCC.
* Return response and ccevent.
