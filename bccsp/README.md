# bccsp

> 源码版本：Fabric v3.1.5

区块链密码服务提供者（Blockchain Crypto Service Provider，BCCSP）封装了哈希、签名、验证和加解密操作。**该包已移到 [fabric-lib-go](https://github.com/hyperledger/fabric-lib-go) 仓库**，主仓库以依赖方式引用 `github.com/hyperledger/fabric-lib-go/bccsp`。

### 接口

`BCCSP` 接口的方法分为三类：

* 密钥：`KeyGen`、`KeyDeriv`、`KeyImport` 和 `GetKey`；
* 哈希：`Hash` 和 `GetHash`；
* 签名和加解密：`Sign`、`Verify`、`Encrypt` 和 `Decrypt`。

密钥用 `Key` 接口表示，通过主题密钥标识符（SKI）查找。各操作的算法由选项参数指定。

### 实现

| 实现 | 说明 |
|---|---|
| `sw` | 纯软件实现，密钥保存在文件中，为默认选项 |
| `pkcs11` | 通过 PKCS #11 接口使用硬件安全模块（HSM），私钥不离开硬件 |

使用 `pkcs11` 时，需要自行编译 Peer 和排序节点，加上 `GO_TAGS=pkcs11` 参数。

从 v3.0 起，`sw` 支持 Ed25519 签名。通道启用 `V3_0` 能力后，才能使用 Ed25519 证书。

### 初始化

`factory` 子包中的 `InitFactories` 根据配置创建实例，只执行一次。Peer 的配置位于 `core.yaml` 的 `peer.BCCSP`，由 `internal/peer/common/common.go#InitCrypto()` 读取；排序节点的配置位于 `orderer.yaml` 的 `General.BCCSP`。

BCCSP 主要供 [MSP](../msp/README.md) 使用。

1.4 及更早版本的说明见 [附录](../legacy/README.md)。
