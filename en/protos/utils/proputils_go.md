### proputils.go

> Source version: Fabric 1.4 and earlier

#### CreateChaincodeProposal

* Serialize the node's identity certificate and use it with a nonce to compute the transaction ID.
* Build a ChaincodeHeaderExtension containing the ChaincodeID.
* Build a ChaincodeProposalPayload containing the ChaincodeSpec.
* Get the timestamp.
* Build the Header.
* Return the Proposal.
