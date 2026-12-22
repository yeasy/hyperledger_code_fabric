### common.go

> 源码版本：Fabric 1.4 及更早版本

`peer` 各子命令共用的变量和函数。

#### init

给 7 个函数变量赋默认值，包括创建 endorser、broadcast、deliver 客户端，获取签名身份、orderer 地址和客户端 TLS 证书的函数。单元测试可以替换这些变量。

#### InitCmd

在各子命令执行前初始化配置、日志和本地 MSP，参见 [main.go](../main_go.md)。

#### InitConfig

通过 viper 查找并读取 `core.yaml`。

#### InitCrypto

初始化 BCCSP，并加载本地 MSP。

#### SetBCCSPKeystorePath

把 `peer.BCCSP.SW.FileKeyStore.KeyStore` 转换为绝对路径，相对路径以配置文件所在目录为基准。

#### GetDefaultSigner

获得本地 MSP 的默认签名身份。

#### GetOrdererEndpointOfChain

获得指定通道的所有 orderer 地址。

* 构造 ChaincodeInvocationSpec，调用系统链码 cscc 的 GetConfigBlock 方法；
* 创建提案并签名；
* 调用 `endorserClient.ProcessProposal()` 发送给 Peer；
* 从应答中取出配置区块，返回通道配置中的 orderer 地址。

#### configFromEnv

根据前缀（`peer` 或 `orderer`）从 viper 中读取地址、TLS 和连接超时等客户端配置。连接超时默认为 3 秒。
