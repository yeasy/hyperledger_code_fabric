### join.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer channel join` command. The client only builds and sends the proposal. The peer does the work of joining the channel.

The figure below shows the signed proposal. The light blue fields are specific to joining a channel.

![Structure of the SignedProposal used to join a channel](../_images/signed_proposal.svg)

* The client reads the genesis block file given with `-b` and creates a ChaincodeSpec (CS). The first element of its Input.Args is cscc.JoinChain, and the second is the genesis block.
* It uses the CS to build a ChaincodeInvocationSpec (CIS).
* It uses the CIS to create and sign a Proposal whose channel header has the type CONFIG.
* The client calls the peer's `ProcessProposal()` method over gRPC, and the system chaincode cscc handles the request. cscc checks the genesis block and requires the proposal signer to be an admin of the local MSP. It then creates the local ledger and the channel resources from the genesis block and initializes the system chaincodes on the channel.
* While creating the channel resources, the peer reads the orderer addresses from the channel configuration and starts the gossip service for the channel. After that, it can receive blocks from the orderer or from other peers.
