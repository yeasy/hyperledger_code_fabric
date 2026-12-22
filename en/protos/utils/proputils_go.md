### proputils.go

> Source version: Fabric 1.4 and earlier

#### CreateChaincodeProposal

Builds a transaction proposal from a ChaincodeInvocationSpec:

1. Generate a nonce, concatenate it with the caller's serialized identity, and compute the SHA-256 hash of the result to obtain the transaction ID.
2. Build a ChaincodeHeaderExtension containing the ChaincodeID.
3. Build a ChaincodeProposalPayload containing the ChaincodeInvocationSpec.
4. Get the timestamp.
5. Build the Header.
6. Return the Proposal and the transaction ID.
