### policyparser.go

> Source version: Fabric 1.4 and earlier

This file primarily provides `FromString(policy string) (*common.SignaturePolicyEnvelope, error)`, which parses a policy string, such as `AND('Org1MSP.member', 'Org2MSP.member')`, into a policy envelope.
