### getinfo.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer channel getinfo` command.

The handler, `getinfo()`, calls InitCmdFactory for initialization and then calls `getBlockChainInfo()`, which works as follows.

* It builds a ChaincodeInvocationSpec that calls GetChainInfo on the system chaincode qscc with the channel ID.
* It calls `CreateProposalFromCIS()` to create a proposal and signs it.
* It calls `EndorserClient.ProcessProposal()` to send the proposal to the peer.
* It decodes the response into a BlockchainInfo structure, which the command prints as JSON.
