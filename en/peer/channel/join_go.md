### join.go

> Source version: Fabric 1.4 and earlier

The join process is straightforward. The peer does most of the work.

As with the other commands, initialization begins with a call to InitCmdFactory.

![Signed Proposal structure](../_images/signed_proposal.png)

* The client first creates a ChaincodeSpec (CS). The first element of Args in its input is CSCC.JoinChain, which specifies the configuration chaincode operation to invoke. The second is the genesis block of the channel the peer is joining.
* The client uses the CS to build a ChaincodeInvocationSpec (CIS).
* It uses the CIS to create and sign a Proposal with a channel header of type CONFIG.
* The client sends the Proposal to the endorser over gRPC and calls ProcessProposal() to process it. The endorser uses the configuration system chaincode to initialize the local blockchain and retrieves the ordering service address from the channel configuration.
* Once initialization is complete, the peer can receive gossip messages and other traffic from the channel.
