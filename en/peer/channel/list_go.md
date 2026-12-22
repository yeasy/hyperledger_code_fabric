### list.go

> Source version: Fabric 1.4 and earlier

As with the other commands, initialization begins with a call to InitCmdFactory.


The main steps are as follows.

* The client first creates a ChaincodeSpec (CS). The first element of Args in its input is CSCC.GetChannels, which specifies the configuration chaincode operation to invoke.
* The client uses the CS to build a ChaincodeInvocationSpec (CIS).
* It uses the CIS to create and sign a Proposal with a channel header of type ENDORSER_TRANSACTION.
* The client sends the Proposal to the endorser (the target peer) over gRPC and calls ProcessProposal() to process it. The endorser uses the configuration system chaincode to query and return information about local blockchains.
* On success, the client receives a response from the peer, extracts the list of application channels, and prints it.
