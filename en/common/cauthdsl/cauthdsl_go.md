### cauthdsl.go

> Source version: Fabric 1.4 and earlier

This file primarily implements the `compile` function:

```go
func compile(policy *cb.SignaturePolicy, identities []*mb.MSPPrincipal, deserializer msp.IdentityDeserializer) (func([]IdentityAndSignature, []bool) bool, error)
```

It compiles a signature policy into an evaluation function. The `[]bool` parameter of that function marks the signatures already used, so that each signature counts only once.
