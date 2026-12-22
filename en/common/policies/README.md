## policies

> Source version: Fabric 1.4 and earlier

This package manages policies and checks whether signatures satisfy them.

There are two types of policies, SignaturePolicy and ImplicitMetaPolicy.

* SignaturePolicy: Requires a set of signatures to contain a particular combination. For example, a policy might require at least 3 signatures, including 1 from an administrator and 2 from members. The [common/cauthdsl](../cauthdsl/README.md) package implements this type.
* ImplicitMetaPolicy: Depends on the results of the policies with a specified name in each immediate subgroup.

An implicit meta policy has the following structure. The threshold field is the minimum number of sub-policies that must be satisfied: one for the ANY rule, all of them for ALL, and more than half for MAJORITY.

```go
type implicitMetaPolicy struct {
	threshold   int
	subPolicies []Policy

	// Only used for logging
	managers      map[string]*ManagerImpl
	subPolicyName string
}
```
