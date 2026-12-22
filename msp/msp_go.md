## msp.go

> 源码版本：Fabric 1.4 及更早版本

定义成员服务提供者（Membership Service Provider，MSP）的基本接口，包括：

* MSPManager：管理多个 MSP。
* MSP：成员服务提供者的抽象，用于反序列化和校验身份、检查身份是否符合指定的主体（principal），以及获取签名身份。
* Identity：身份，支持校验证书、验证签名和序列化等操作。
* SigningIdentity：继承自 Identity，进一步支持签名功能。
