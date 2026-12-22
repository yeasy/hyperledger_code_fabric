### policy.go

> 源码版本：Fabric 1.4 及更早版本

policy 结构保存由 `compile` 生成的求值函数。

```go
type policy struct {
	evaluator    func([]IdentityAndSignature, []bool) bool
	deserializer msp.IdentityDeserializer
}
```

对外提供的 Evaluate() 方法先按身份对签名去重，再调用求值函数。

```go
func (p *policy) Evaluate(signatureSet []*cb.SignedData) error {
	if p == nil {
		return fmt.Errorf("No such policy")
	}
	idAndS := make([]IdentityAndSignature, len(signatureSet))
	for i, sd := range signatureSet {
		idAndS[i] = &deserializeAndVerify{
			signedData:   sd,
			deserializer: p.deserializer,
		}
	}

	ok := p.evaluator(deduplicate(idAndS), make([]bool, len(signatureSet)))
	if !ok {
		return errors.New("signature set did not satisfy policy")
	}
	return nil
}
```

此外，工厂方法 `NewPolicyProvider(deserializer msp.IdentityDeserializer) policies.Provider` 返回的 Provider 可根据序列化的策略创建 policy。
