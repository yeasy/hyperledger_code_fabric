#### sigfilter.go

> Source version: Fabric 1.4 and earlier

Implements the signature filter.

```go
// SigFilterSupport provides the resources required for the signature filter
type SigFilterSupport interface {
	// PolicyManager returns a reference to the current policy manager
	PolicyManager() policies.Manager
	// OrdererConfig returns the config.Orderer for the channel and whether the Orderer config exists
	OrdererConfig() (channelconfig.Orderer, bool)
}

// SigFilter stores the name of the policy to apply to deliver requests to
// determine whether a client is authorized
type SigFilter struct {
	normalPolicyName      string
	maintenancePolicyName string
	support               SigFilterSupport
}
```

NewSigFilter creates a signature filter.

#### Apply

* Selects a policy based on the channel's consensus state: maintenancePolicyName in the MAINTENANCE state, and normalPolicyName otherwise.
* Checks whether the message's signature satisfies the policy and returns an ErrPermissionDenied error if it does not.
