## cauthdsl

> Source version: Fabric 1.4 and earlier

This package parses, constructs, and evaluates signature policies (SignaturePolicy).

Fabric has two main types of policies: signature policies and implicit meta policies (ImplicitMetaPolicy). The [common/policies](../policies/README.md) package implements the latter.

A signature policy is expressed as a SignaturePolicyEnvelope structure, defined in [protos/common/policies.pb.go](https://github.com/hyperledger/fabric/blob/v1.4.12/protos/common/policies.pb.go#L126-L133).

```go
type SignaturePolicyEnvelope struct {
	Version    int32
	Rule       *SignaturePolicy
	Identities []*msp.MSPPrincipal
	// protobuf tags and internal fields omitted
}
```

Rule refers to the principals in Identities by index and specifies which of them must sign. A principal can be a member or administrator of an organization, or a specific identity.
