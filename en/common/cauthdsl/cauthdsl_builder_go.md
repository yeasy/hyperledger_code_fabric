### cauthdsl_builder.go

> Source version: Fabric 1.4 and earlier

This file defines several common policies.

These include:

* AcceptAllPolicy
* RejectAllPolicy

It also provides common constructors, including:

* Envelope(policy *cb.SignaturePolicy, identities [][]byte) *cb.SignaturePolicyEnvelope creates a policy envelope.

Policy constructors include:
* SignedBy(index int32) *cb.SignaturePolicy creates a signature policy that requires a specific signer.
* SignedByMspMember(mspId string) *cb.SignaturePolicyEnvelope creates a signature policy that requires a signature from at least one member of the specified MSP.
* SignedByMspAdmin(mspId string) *cb.SignaturePolicyEnvelope creates a signature policy that requires a signature from at least one administrator of the specified MSP.
* SignedByAnyMember(ids []string) *cb.SignaturePolicyEnvelope requires a signature from any member of any organization in the supplied list.
* SignedByAnyAdmin(ids []string) *cb.SignaturePolicyEnvelope requires a signature from any administrator of any organization in the supplied list.

The following methods combine policies using AND, OR, or a minimum number of policies from a set:
* And(lhs, rhs *cb.SignaturePolicy) *cb.SignaturePolicy requires both policies to be satisfied.
* Or(lhs, rhs *cb.SignaturePolicy) *cb.SignaturePolicy requires at least one of the two policies to be satisfied.
* NOutOf(n int32, policies []*cb.SignaturePolicy) *cb.SignaturePolicy requires at least n policies in the set to be satisfied.
