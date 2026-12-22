### policyparser.go

> 源码版本：Fabric 1.4 及更早版本

主要提供了 `FromString(policy string) (*common.SignaturePolicyEnvelope, error) ` 方法，将字符串指定的策略生成 Policy 信封结构。