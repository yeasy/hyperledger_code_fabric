## Joining a Channel

> Source version: Fabric 1.4 and earlier, update pending

The main steps are:

* The client first creates a ChaincodeSpec struct. The first element of Args in its input is CSCC.JoinChain, which specifies the operation to invoke on the configuration chaincode. The second is the genesis block of the channel to join.
* The client uses ChaincodeSpec to construct a ChaincodeInvocationSpec struct.
* The client uses ChaincodeInvocationSpec to create and sign a Proposal with the channel header type set to CONFIG.
* The client sends the signed Proposal over gRPC to the Endorser (the target peer) by calling `ProcessProposal(ctx context.Context, in *SignedProposal, opts ...grpc.CallOption) (*ProposalResponse, error)`. The configuration system chaincode handles most of the work of initializing the local chain.
* Once initialization is complete, the peer can receive Gossip messages and other messages from the channel.

The key data structures include ChaincodeSpec, ChaincodeInvocationSpec, and Proposal.
