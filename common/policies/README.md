## policies

> 源码版本：Fabric 1.4 及更早版本

负责管理策略并校验签名是否满足策略。

策略包括 SignaturePolicy 和 ImplicitMetaPolicy 两种。

* SignaturePolicy：签名策略，要求签名集合满足特定组合，例如至少 3 个签名，其中 1 个来自管理员，2 个来自成员。由 [common/cauthdsl](../cauthdsl/README.md) 包实现。
* ImplicitMetaPolicy：隐式元策略，根据各直接子组中指定名称的策略的结果来判断。

隐式元策略的结构如下。其中 threshold 是至少需要满足的子策略个数：规则为 ANY 时是 1，为 ALL 时是全部，为 MAJORITY 时是过半数。

```go
type implicitMetaPolicy struct {
	threshold   int
	subPolicies []Policy

	// Only used for logging
	managers      map[string]*ManagerImpl
	subPolicyName string
}
```
