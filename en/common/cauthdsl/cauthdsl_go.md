### cauthdsl.go

> Source version: Fabric 1.4 and earlier

This file primarily implements `func compile(policy *cb.SignaturePolicy, identities []*mb.MSPPrincipal, deserializer msp.IdentityDeserializer) (func([]*cb.SignedData, []bool) bool, error) `.

Given a policy structure, compile returns an evaluation function and an error, `func([]*cb.SignedData, []bool) bool, error`. The function evaluates the policy.
