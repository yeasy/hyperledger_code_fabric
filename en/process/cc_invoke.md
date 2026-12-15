## Chaincode Invocation

The implementation follows these basic steps:

* First, create a SignedProposal message. Use the supplied parameters to generate a ChaincodeSpec, with Input set to the invocation arguments. Then use the ChaincodeSpec, chainID, signer's identity, and other information to generate a ChaincodeInvocationSpec. Wrap it in a Proposal with the channel header type set to ENDORSER_TRANSACTION and sign the Proposal.
* Use EndorserClient to send the signed Proposal in a gRPC message to the specified peer (the endorser). Call `ProcessProposal(ctx context.Context, in *SignedProposal, opts ...grpc.CallOption) (*ProposalResponse, error)` for endorsement. The peer simulates the chaincode invocation transaction. If the simulation succeeds, the peer returns a ProposalResponse message with the endorsement signature.
* Use the ProposalResponse message from the peer to create a SignedTX (a signed transaction in an Envelop structure).
* Use BroadcastClient to send the transaction message over a gRPC channel to the orderer for network-wide ordering and broadcast to peers for validation and commitment.

Note that invoke is asynchronous. A successful invoke guarantees only that the orderer has received the transaction for ordering. It does not guarantee that the transaction will ultimately be written to the ledger. For example, the committer may reject the transaction if it fails validation. Use eventHub or a query to confirm whether the transaction was written to the ledger.
