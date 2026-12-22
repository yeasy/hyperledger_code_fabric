## cauthdsl

> Source version: Fabric 1.4 and earlier

This package implements Policy data structures and methods, including those for validation and construction.

Fabric has two main types of policies: signature policies (SignaturePolicy) and implicit meta policies (ImplicitMetaPolicy).

The most common type, the signature policy, uses the SignaturePolicyEnvelope structure defined in [protos/common/policies.pb.go](https://github.com/hyperledger/fabric/blob/v1.0.0/protos/common/policies.pb.go#L94-L98).

```go
type SignaturePolicyEnvelope struct {
	Version    int32                   `protobuf:"varint,1,opt,name=version" json:"version,omitempty"`
	Rule       *SignaturePolicy        `protobuf:"bytes,2,opt,name=rule" json:"rule,omitempty"`
	Identities []*common1.MSPPrincipal `protobuf:"bytes,3,rep,name=identities" json:"identities,omitempty"`
}
```

A signature policy checks whether signatures satisfy the requirements of the specified principal, such as a particular individual or identity.

The more general implicit meta policy has a recursive structure. It can depend on other policies, with signature policies at the lowest level.
