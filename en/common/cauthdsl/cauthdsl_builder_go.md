### cauthdsl_builder.go

> Source version: Fabric 1.4 and earlier

This file defines common signature policies and functions for constructing them.

The predefined policies are:

* `AcceptAllPolicy` always passes.
* `RejectAllPolicy` always fails.

The following functions construct policies:

* `Envelope(policy *cb.SignaturePolicy, identities [][]byte) *cb.SignaturePolicyEnvelope` creates a policy envelope from the given rule and identities.
* `SignedBy(index int32) *cb.SignaturePolicy` requires the signer to match the principal at position `index` in the principal list.
* `SignedByMspMember(mspId string) *cb.SignaturePolicyEnvelope` requires a signature from at least one member of the specified MSP.
* `SignedByMspAdmin(mspId string) *cb.SignaturePolicyEnvelope` requires a signature from at least one administrator of the specified MSP.
* `SignedByAnyMember(ids []string) *cb.SignaturePolicyEnvelope` requires a signature from at least one member of any MSP in the supplied list.
* `SignedByAnyAdmin(ids []string) *cb.SignaturePolicyEnvelope` requires a signature from at least one administrator of any MSP in the supplied list.

Similar functions, such as `SignedByMspClient` and `SignedByAnyPeer`, cover the client and peer roles.

The following functions combine policies:

* `And(lhs, rhs *cb.SignaturePolicy) *cb.SignaturePolicy` requires both policies to be satisfied.
* `Or(lhs, rhs *cb.SignaturePolicy) *cb.SignaturePolicy` requires at least one of the two policies to be satisfied.
* `NOutOf(n int32, policies []*cb.SignaturePolicy) *cb.SignaturePolicy` requires at least n of the supplied policies to be satisfied.
