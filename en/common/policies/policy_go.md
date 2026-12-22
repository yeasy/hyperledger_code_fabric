### policy.go

> Source version: Fabric 1.4 and earlier

This file defines the policy interfaces and the policy manager, ManagerImpl. The main interfaces are:

* Policy determines whether a set of signatures satisfies a policy.
* Provider creates a Policy from its serialized form.
* Manager looks up policies by name and sub-managers by path.
* ChannelPolicyManagerGetter retrieves the policy manager for a specified channel.

The ManagerImpl struct implements the Manager interface. Each instance corresponds to a group in the channel configuration. If a policy does not exist, GetPolicy returns a policy that always rejects, along with false.

```go
type ManagerImpl struct {
	path     string // The group level path
	policies map[string]Policy
	managers map[string]*ManagerImpl
}
```
