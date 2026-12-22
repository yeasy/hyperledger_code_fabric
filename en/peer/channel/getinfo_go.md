### getinfo.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer channel` getinfo command.

The command handler, getinfo, first calls InitCmdFactory for initialization. It then calls getBlockChainInfo to retrieve the information in the following steps.

* Builds a ChaincodeInvocationSpec for qscc.
* Calls CreateProposalFromCIS to create a transaction proposal.
* Signs the proposal.
* Uses EndorserClient.ProcessProposal to send the proposal to the endorser for endorsement.
* Receives the chaincode execution result, decodes it into a BlockchainInfo structure, and returns it.
