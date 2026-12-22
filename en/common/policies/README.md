## policies

> Source version: Fabric 1.4 and earlier

Handles policies.

Fabric currently supports two types of policies, ImplicitMetaPolicy and SignaturePolicy.

* ImplicitMetaPolicy: Evaluates the results of other policies, typically those in subordinate namespaces.
* SignaturePolicy: Checks whether a set of signatures contains a combination that meets specified conditions. For example, a policy might require at least 3 signatures, including 1 from an administrator and 2 from members.


```go
type implicitMetaPolicy struct {
	conf        *cb.ImplicitMetaPolicy
	threshold   int
	subPolicies []Policy
}
```
