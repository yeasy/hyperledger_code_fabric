### cauthdsl_builder.go

> 源码版本：Fabric 1.4 及更早版本

定义常见的签名策略及其构造方法。

预定义的策略包括：

* `AcceptAllPolicy`：总是通过。
* `RejectAllPolicy`：总是拒绝。

构造策略的方法包括：

* `Envelope(policy *cb.SignaturePolicy, identities [][]byte) *cb.SignaturePolicyEnvelope`：用给定的规则和身份构造策略信封结构。
* `SignedBy(index int32) *cb.SignaturePolicy`：要求签名者符合主体列表中下标为 `index` 的主体。
* `SignedByMspMember(mspId string) *cb.SignaturePolicyEnvelope`：要求至少一个签名来自指定 MSP 的成员。
* `SignedByMspAdmin(mspId string) *cb.SignaturePolicyEnvelope`：要求至少一个签名来自指定 MSP 的管理员。
* `SignedByAnyMember(ids []string) *cb.SignaturePolicyEnvelope`：要求至少一个签名来自给定 MSP 列表中任一 MSP 的成员。
* `SignedByAnyAdmin(ids []string) *cb.SignaturePolicyEnvelope`：要求至少一个签名来自给定 MSP 列表中任一 MSP 的管理员。

对于 client 和 peer 角色，也有 `SignedByMspClient`、`SignedByAnyPeer` 等对应方法。

组合策略的方法包括：

* `And(lhs, rhs *cb.SignaturePolicy) *cb.SignaturePolicy`：两个策略都满足。
* `Or(lhs, rhs *cb.SignaturePolicy) *cb.SignaturePolicy`：至少满足两个策略之一。
* `NOutOf(n int32, policies []*cb.SignaturePolicy) *cb.SignaturePolicy`：至少满足给定策略中的 n 个。
