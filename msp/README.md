# msp

> 源码版本：Fabric v3.1.5

成员服务提供者（Membership Service Provider，MSP）判断一个身份是否有效，以及它属于哪个组织、具有什么角色。**MSP 只验证身份，不颁发证书。** 通常一个组织对应一个 MSP。

### 接口

`msp/msp.go` 定义了主要接口：

* `MSP`：一个组织的成员规则，可以解析身份（`DeserializeIdentity`）、验证身份（`Validate`），以及判断身份是否符合策略的要求（`SatisfiesPrincipal`）；
* `MSPManager`：管理一个通道中所有组织的 MSP，根据 MSP ID 选择对应的 MSP；
* `Identity`：身份，可以验证签名；
* `SigningIdentity`：本节点或客户端自己的身份，可以签名。

### 实现

`msp/factory.go#New()` 根据类型和版本创建实例：

* **bccsp：** 基于 X.509 证书，为默认类型，由 `msp/mspimpl.go` 实现；
* **idemix：** 基于零知识证明，可以隐藏交易者的身份，由 `msp/idemix.go` 封装外部的 idemix 库。

通道 MSP 的版本由通道能力决定。启用 `V3_0` 能力后，支持 Ed25519 证书，但通道中不能再使用 idemix 类型的 MSP。

### 验证身份

`msp/mspimpl.go#bccspmsp.Validate()` 依次检查：

1. 公钥算法受支持：ECDSA 始终支持，Ed25519 只有本地 MSP 和启用 `V3_0` 的通道 MSP 支持；
2. 证书由本组织的根证书或中间证书颁发；
3. 证书不在吊销列表（CRL）中；
4. 证书的组织单元（OU）符合配置。

该方法不检查证书是否过期。证书的有效期由调用方另行检查，例如 Peer 的 `ExpirationCheck` 过滤器。

启用节点 OU（NodeOUs）后，角色由证书中的 OU 决定，分为 client、peer、admin 和 orderer。`admincerts` 中列出的证书仍视为管理员。

### 本地 MSP 和通道 MSP

* **本地 MSP** 位于节点的文件系统，由 `msp/mgmt/mgmt.go#GetLocalMSP()` 获取，用于签名，以及检查不涉及通道的请求；
* **通道 MSP** 保存在通道配置中，不含私钥，用于验证通道中的身份。

本地 MSP 目录的主要内容如下，由 `msp/configbuilder.go#GetLocalMspConfig()` 读取：

| 目录或文件 | 内容 |
|---|---|
| `cacerts` | 根证书 |
| `intermediatecerts` | 中间证书 |
| `signcerts` | 节点自己的证书 |
| `keystore` | 使用软件实现时，默认存放节点的签名私钥。私钥由硬件安全模块保管时，此目录为空 |
| `tlscacerts` | TLS 根证书 |
| `crls` | 证书吊销列表 |
| `config.yaml` | 节点 OU 等配置 |

1.4 及更早版本的说明见 [附录](../legacy/README.md)。
