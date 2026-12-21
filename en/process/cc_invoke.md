## Chaincode Invocation

> Source version: Fabric 1.4 and earlier, update pending

The implementation follows these basic steps:

* First, create a SignedProposal message. Use the supplied parameters to generate a ChaincodeSpec, with Input set to the invocation arguments. Then use the ChaincodeSpec, chainID, signer's identity, and other information to generate a ChaincodeInvocationSpec. Wrap it in a Proposal with the channel header type set to ENDORSER_TRANSACTION and sign the Proposal.
* Use EndorserClient to send the signed Proposal in a gRPC message to the specified peer (the endorser). Call `ProcessProposal(ctx context.Context, in *SignedProposal, opts ...grpc.CallOption) (*ProposalResponse, error)` for endorsement. The peer simulates the chaincode invocation transaction. If the simulation succeeds, the peer returns a ProposalResponse message with the endorsement signature.
* Use the ProposalResponse message from the peer to create a SignedTX (a signed transaction in an Envelop structure).
* Use BroadcastClient to send the transaction message over a gRPC channel to the orderer for network-wide ordering and broadcast to peers for validation and commitment.

A successful submission to the orderer does not tell you whether the transaction changed the world state. An invalid transaction still appears in the block. Check its [validation result](peer_commit.md) using the transaction ID.
