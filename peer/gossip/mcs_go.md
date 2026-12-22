### mcs.go

> 源码版本：Fabric 1.4 及更早版本

MSPMessageCryptoService 实现 MessageCryptoService 接口，为 gossip 消息提供身份校验、签名和验签，不涉及加密。

#### NewMCS

创建 MSPMessageCryptoService 实例，有 3 个参数：

* policies.ChannelPolicyManagerGetter：获取指定通道的策略管理器。
* crypto.LocalSigner：用本地身份签名。
* mgmt.DeserializersManager：管理身份反序列化器。

#### ValidateIdentity

验证远端 Peer 的身份。身份无效、已撤销或已过期时返回错误。

#### GetPKIidOfCert

返回 Peer 身份的 PKI-ID，出错时返回 nil。该方法只计算哈希，不验证身份是否有效。

* 反序列化 peerIdentity，得到 MSP ID 和身份内容（IdBytes）；
* 拼接两者，返回其 SHA-256 哈希值。

#### VerifyBlock

验证区块的签名和内容。任何一步不满足都返回错误。

* 把传入的字节数组反序列化为 common.Block 结构；
* 区块头中的序号与传入的 seqNum 一致；
* 区块所属通道与传入的 chainID 一致；
* 区块包含元数据，且能取出其中的签名；
* Header.DataHash 等于 block.Data 的哈希值；
* 用通道的 BlockValidation 策略评估元数据中的签名。

#### Sign

用本地身份对消息签名。

#### Verify

用 peerIdentity 对应的公钥验证消息签名。

* 调用 `getValidatedIdentity()` 获得 identity 和 chainID；
* 如果 chainID 为空，说明 peerIdentity 属于本地 MSP，直接调用 `identity.Verify()`；
* 否则调用 `VerifyByChannel()`，签名须满足对应通道的读策略。

#### VerifyByChannel

用 chainID 对应通道的应用读策略（`/Channel/Application/Readers`）评估消息和签名。

#### Expiration

返回 peerIdentity 的过期时间。

#### getValidatedIdentity

校验 peerIdentity，返回 MSP 身份和对应的 chainID。

* 反序列化 peerIdentity，得到 SerializedIdentity 结构；
* 用本地 MSP 的反序列化器尝试解析。如果成功，且身份格式正确、MSP ID 与本地一致，则返回该身份、空的 chainID 和 `Validate()` 的结果；
* 否则依次用各通道的反序列化器解析并验证，返回第一个通过的身份及其 chainID。都不通过时返回错误。

身份格式不正确时，直接返回错误，不再尝试其他通道。
