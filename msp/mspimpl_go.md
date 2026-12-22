## mspimpl.go

> 源码版本：Fabric 1.4 及更早版本

bccspmsp 结构是 MSP 接口的默认实现，以 BCCSPNewOpts 为选项调用 `msp.New()` 方法即可创建。其密码学操作由 `factory.GetDefault()` 返回的 BCCSP 完成，具体算法取决于配置。

主要方法包括：

* Setup()：根据给定的配置进行初始化。
* GetType()：返回类型 `FABRIC`（值为 0）。
* GetIdentifier()：返回 MSP 的名称。
* GetDefaultSigningIdentity()：返回本 MSP 的默认签名身份。
* GetSigningIdentity()：尚未实现，总是返回错误。
* Validate()：校验给定的 Identity 对象。
* DeserializeIdentity()：从序列化数据中解析出 Identity 对象。
* SatisfiesPrincipal()：检查某个 Identity 是否符合给定的主体（MSPPrincipal）。
* getIdentityFromConf()：解析 MSP 配置中 PEM 格式的 X.509 证书，生成 Identity 对象。
* getSigningIdentityFromConf()：在上述基础上获取对应的私钥，生成可签名的 Identity 对象。私钥优先从 BCCSP 的密钥库中查找，找不到时从配置中导入。
