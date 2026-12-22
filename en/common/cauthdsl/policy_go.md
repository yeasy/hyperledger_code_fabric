### policy.go

> Source version: Fabric 1.4 and earlier

Each policy structure contains an evaluator function.

```go
type policy struct {
	evaluator func([]*cb.SignedData, []bool) bool
}
```

The exported Evaluate() method calls the private evaluator() function.

```go
func (p *policy) Evaluate(signatureSet []*cb.SignedData) error {
	if p == nil {
		return fmt.Errorf("No such policy")
	}

	ok := p.evaluator(signatureSet, make([]bool, len(signatureSet)))
	if !ok {
		return errors.New("Failed to authenticate policy")
	}
	return nil
}
```

The file also provides NewPolicyProvider(deserializer msp.IdentityDeserializer) policies.Provider as a factory function.
