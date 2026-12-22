### cauthdsl.go

> 源码版本：Fabric 1.4 及更早版本

主要实现了 `compile` 方法：

```go
func compile(policy *cb.SignaturePolicy, identities []*mb.MSPPrincipal, deserializer msp.IdentityDeserializer) (func([]IdentityAndSignature, []bool) bool, error)
```

该方法将签名策略编译为一个求值函数。求值函数的 `[]bool` 参数标记已使用的签名，保证每个签名只计入一次。
