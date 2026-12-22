### txutils.go

> Source version: Fabric 1.4 and earlier

#### CreateSignedTx(proposal, signer, resps)

Creates a signed transaction from a proposal and its endorsement responses. The resps parameter is variadic and accepts one or more `ProposalResponse` values.

The function first checks the following conditions and returns an error if any of them is not met:

* There is at least one endorsement response, and the status code of the first response is between 200 and 399.
* The signer matches the creator in the proposal header.
* All `ProposalResponse.Payload` values are identical byte for byte, which means that the endorsers produced the same simulation results.

It then assembles the transaction as shown in the diagram below and signs it.

The gray text in the diagram shows whether each part comes from the proposal or from the endorsement responses.

![Envelope assembled by CreateSignedTx() and the source of each part](../_images/structure_of_Envelope.svg)
