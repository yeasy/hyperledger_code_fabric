#### sigfilter.go

> 源码版本：Fabric 1.4 及更早版本

签名过滤器的实现。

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

NewSigFilter 创建一个签名过滤器实例。

#### Apply

* 根据通道的共识状态选择策略：维护状态（MAINTENANCE）下使用 maintenancePolicyName，否则使用 normalPolicyName。
* 检查消息的签名是否满足该策略，不满足时返回 ErrPermissionDenied 错误。
