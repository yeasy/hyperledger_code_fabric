### policy.go

> Source version: Fabric 1.4 and earlier

This file defines three policy interfaces and a struct that implements all three.

* ChannelPolicyManagerGetter retrieves the policy manager for a specified channel.
* Manager manages the policies for a channel.
* Proposer handles policy updates.

The ManagerImpl struct implements all three interfaces and serves as the main entry point for policy operations.

```go
type ManagerImpl struct {
	parent        *ManagerImpl
	basePath      string
	fqPrefix      string
	providers     map[int32]Provider
	config        *policyConfig
	pendingConfig map[interface{}]*policyConfig
	pendingLock   sync.RWMutex

	// SuppressSanityLogMessages when set to true will prevent the sanity checking log
	// messages.  Useful for novel cases like channel templates
	SuppressSanityLogMessages bool
}
```
