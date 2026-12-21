## Chaincode Instantiation

> Source version: Fabric 1.4 and earlier, update pending

The main steps are as follows:

* First, create a SignedProposal message, much as the chaincode installation command does. Note that instantiate and upgrade support parameters such as policy, escc, and vscc. In the LSCC ChaincodeSpec, Input includes the operation type (“deploy”), channel ID, ChaincodeDeploymentSpec, endorsement policy, escc, and vscc.
* Use EndorserClient to send the signed Proposal in a gRPC message to the specified peer (the endorser). Call `ProcessProposal(ctx context.Context, in *SignedProposal, opts ...grpc.CallOption) (*ProposalResponse, error)` for endorsement. The peer simulates the transaction that invokes LSCC and starts the chaincode container. If instantiation succeeds, the peer returns a ProposalResponse message that includes the endorsement signature.
* Use the ProposalResponse message from the peer to create a SignedTX (a signed transaction in an Envelop structure).
* Use BroadcastClient to send the transaction message over a gRPC channel to the orderer. The orderer establishes a network-wide transaction order and broadcasts the transaction to peers for validation and commitment.
