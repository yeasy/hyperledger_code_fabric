### list.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer channel list` command. The main steps are as follows.

* The client creates a ChaincodeSpec whose Input.Args has a single element, cscc.GetChannels, and uses it to build a ChaincodeInvocationSpec.
* It creates and signs a Proposal whose channel header has the type ENDORSER\_TRANSACTION.
* The client calls the peer's `ProcessProposal()` method over gRPC, and the system chaincode cscc looks up and returns the local channels. The proposal signer must be a member of the local MSP.
* The client extracts the channel list from the response and prints it.
