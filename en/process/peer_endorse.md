## How a Peer Endorses a Proposal

The client sends a transaction proposal over gRPC to a peer that supports the endorser role.

Transaction proposals can request chaincode installation, instantiation, upgrades, invocations, or queries. They can also request that a peer join a channel or list its channels.

When the peer receives a request, it calls `core/endorser/endorser.go#Endorser.ProcessProposal(ctx context.Context, signedProp *pb.SignedProposal) (*pb.ProposalResponse, error)` to process the endorsement.

The endorsement process consists of three main steps:

* Validate the proposal message and check the relevant permissions.
* Simulate the proposal. Start the chaincode container, take a temporary snapshot of the latest world state, execute the chaincode against the snapshot, and record the results in a read-write set.
* Sign the proposal contents and the read-write set, then return a proposal response message.

### Process Overview

The following diagram shows the main steps.

![Endorser ProcessProposal flow](_images/endorser_ProcessProposal.png)

* Validate the proposal, primarily in `core/endorser/endorser.go#Endorser.preProcess()`.
    * Call ValidateProposalMessage() to check the format of the signed proposal. The main checks are as follows:
        * Channel header format: validateCommonHeader() checks whether the header type is valid.
        * Signature header: checkSignatureFromCreator() checks whether the header contains nonce and creators data and whether the signature is valid.
        * Transaction ID: Verify that the ID equals SHA256(nonce+creator) in preparation for subsequent transaction conflict detection.
        * Channel header type: Check that the proposal type is CONFIG or ENDORSER_TRANSACTION.
        * Chaincode format: Check that the chaincode extension field has the correct format.
    * Retrieve the channel header (ChannelHeader) and signature header (SignatureHeader).
    * If the proposal invokes system chaincode (SCC), check that it targets one of the three SCCs that allow external calls: cscc, lscc, or qscc.
    * If the proposal's chainID is nonempty, as it is for most transactions that require ledger access:
        * Check that the transaction ID does not already exist in the local ledger to prevent replay attacks.
        * For user chaincode invocations, check the access control list (ACL). The resource type is `PROPOSE`, and the default policy requires write access to the channel (`CHANNELWRITERS`).
* Simulate the proposal, primarily in `core/endorser/endorser.go#Endorser.SimulateProposal()`.
    * If chainID is nonempty, retrieve the transaction simulator (TxSimulator) and history query executor (HistoryQueryExecutor) for the corresponding ledger. Chaincode execution uses both objects later.
    * Call `SimulateProposal()` to obtain the simulation results and check the status of the returned response. If the status is 500 or higher, create and return a ProposalResponse indicating failure.
* Sign the proposal contents and the resulting read-write set, primarily in `core/endorser/endorser.go#Endorser.endorseProposal()`.
    * This method calls `core/endorser/plugin_endorser.go#PluginEndorser.EndorseWithPlugin()` to endorse the simulation results using either the user-specified ESCC or the system default. It returns a ProposalResponse containing the version, timestamp, simulation results, payload, and endorsement information.
    * Return the ProposalResponse message.


#### The SimulateProposal Method

This method executes the chaincode to determine how it would change the world state and records the results in a read-write set. The main steps are as follows:

* Extract the ChaincodeInvocationSpec from the proposal payload (Proposal.Payload.Input). It contains the path, name, and version of the system or user chaincode to invoke, along with the list of invocation arguments.
* User chaincode must already be installed and instantiated before invocation. Call LSCC.getccdata to retrieve the installed chaincode's ChaincodeData record from the ledger. The record contains the name, version, Escc, Vscc, endorsement policy, data, ID, and instantiation policy. Extract the version and instantiation policy.
* For user chaincode, verify that the instantiation policy in the proposal matches the corresponding policy recorded on the ledger, which was specified when the chaincode was installed. This prevents someone from forging instantiation permissions in an invocation request to make a peer that has the chaincode installed instantiate it on another channel. See FAB-3156 for details.
* Call callChaincode() to execute the chaincode proposal and return a Response and a ChaincodeEvent.
    * Call `core/endorser/support.go#SupportImpl.Execute()`, which in turn calls `core/chaincode/chaincode_support.go#ExecuteChaincode()`. The context carries the transaction simulator and history query executor through these calls.
    * `Execute()` calls `ChaincodeSupport.Launch()` to create and start the chaincode runtime, which is a container for user chaincode. Once the runtime starts, `Execute()` creates a gRPC message for the chaincode and calls `ChaincodeSupport.Execute()` to send the message to the runtime, execute the contract, and return the execution response as a ChaincodeMessage. During execution, the transaction simulator records the read-write set.
    * For operations that deploy or upgrade user chaincode through LSCC, call `Execute()` again to initialize or upgrade the user chaincode instance.
* If chainID is nonempty, call GetTxSimulationResults() to obtain the `TxSimulationResults` structure, from which the read-write set can be extracted.
* Finally, return the standard chaincode definition ChaincodeDefinition, the response pb.Response, the transaction read-write set PubSimulationResults, and the chaincode event ChaincodeEvent.
