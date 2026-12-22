### policyparser.go

> 源码版本：Fabric 1.4 及更早版本

主要提供 `FromString(policy string) (*common.SignaturePolicyEnvelope, error)` 方法，将策略字符串（如 `AND('Org1MSP.member', 'Org2MSP.member')`）解析为策略信封结构。
