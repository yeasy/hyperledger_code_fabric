## cauthdsl

> 源码版本：Fabric 1.4 及更早版本

实现签名策略（SignaturePolicy）的解析、构造和校验。

Fabric 的策略主要分为签名策略和隐式元策略（ImplicitMetaPolicy）两种，后者由 [common/policies](../policies/README.md) 包实现。

签名策略用 SignaturePolicyEnvelope 结构表达，定义在 [protos/common/policies.pb.go](https://github.com/hyperledger/fabric/blob/v1.4.12/protos/common/policies.pb.go#L126-L133) 中。

```go
type SignaturePolicyEnvelope struct {
	Version    int32
	Rule       *SignaturePolicy
	Identities []*msp.MSPPrincipal
	// 省略 protobuf 标签和内部字段
}
```

其中，Rule 按下标引用 Identities 中的主体（principal，如某组织的成员、管理员或某个具体身份），规定需要哪些主体的签名。
