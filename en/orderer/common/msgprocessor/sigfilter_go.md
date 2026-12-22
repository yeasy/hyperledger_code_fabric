#### sigfilter.go

> Source version: Fabric 1.4 and earlier

Implements the signature filter.

```go
// SigFilterSupport provides the resources required for the signature filter
type SigFilterSupport interface {
	// PolicyManager returns a reference to the current policy manager
	PolicyManager() policies.Manager
}

// SigFilter stores the name of the policy to apply to deliver requests to
// determine whether a client is authorized
type SigFilter struct {
	policyName string
	support    SigFilterSupport
}
```

NewSigFilter creates a signature filter.

#### Apply

* Retrieves the filter's policy.
* Evaluates the message against the policy and returns one of three results: reject, forward, or never accept.
