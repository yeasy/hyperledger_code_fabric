### sa.go

> 源码版本：Fabric 1.4 及更早版本

mspSecurityAdvisor 基于 MSP 实现 SecurityAdvisor 接口。

#### NewSecurityAdvisor

创建一个 mspSecurityAdvisor 实例。

#### OrgByPeerIdentity

返回 peerIdentity 所属组织的标识（OrgIdentityType），即 MSP ID。

* 先用本地 MSP 的反序列化器解析 peerIdentity，成功则返回其 MSP ID；
* 否则依次用各通道的反序列化器解析，返回第一个成功结果的 MSP ID；
* 都失败时返回 nil。

该方法不验证身份是否有效，调用者需要自行验证。
