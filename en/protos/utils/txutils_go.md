### txutils.go

> Source version: Fabric 1.4 and earlier

#### CreateSignedTx(proposal, signer, resps)

* Assemble the transaction as shown in the diagram below. A critical step is to compare all `ProposalResponse.Payload` values byte for byte. If multiple endorsers produce different simulation results, the function immediately returns nil.

Note: The resps argument is an array of `ProposalResponse` values.

![Transaction structure](../_images/structure_of_Envelope.png)
