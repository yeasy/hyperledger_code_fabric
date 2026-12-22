# 整体结构

> 源码版本：Fabric v3.1.5

Fabric 主仓库包含 Peer、排序节点和配套工具的代码。不计第三方依赖、测试（包括 `integration`）和模拟代码，共有 700 多个 Go 文件，约 14 万行。

### 目录

| 目录 | 内容 |
|---|---|
| [cmd](cmd/README.md) | 各可执行程序的入口 |
| [internal](peer/README.md) | 命令行和工具的实现，以及 Gateway 服务，不供外部引用 |
| [core](core/README.md) | Peer 的核心功能：背书、验证、账本和链码 |
| [orderer](orderer/README.md) | 排序节点，包括 Raft 和 SmartBFT |
| [common](common/README.md) | Peer 和排序节点共用的功能：通道配置、策略和区块存储 |
| [msp](msp/README.md) | 成员身份的验证 |
| `gossip` | 节点间通信：成员发现、状态同步和[私有数据分发](process/gossip.md) |
| `discovery` | [服务发现](process/discovery.md)，查询节点、通道配置和背书节点组合 |
| [protoutil](protos/README.md) | 构造和解析消息的辅助函数 |
| `ccaas_builder` | 外部链码服务的构建器 |
| `integration` | 集成测试 |
| [sampleconfig](sampleconfig/README.md) | 示例配置 |
| [images](images/README.md) | Docker 镜像的构建文件 |
| [docs](docs/README.md) | 官方文档的源文件 |
| [scripts](scripts/README.md) | 构建、检查和安装脚本 |

`vendor` 目录保存第三方依赖，阅读源码时可以忽略。

### 相关仓库

部分代码已从主仓库拆出，配套组件也有各自的仓库：

| 仓库 | 内容 |
|---|---|
| [fabric-protos](https://github.com/hyperledger/fabric-protos) | 消息和服务的定义，原 `protos` 目录 |
| [fabric-lib-go](https://github.com/hyperledger/fabric-lib-go) | 密码服务、日志和监控，原 `bccsp` 等目录 |
| [fabric-chaincode-go](https://github.com/hyperledger/fabric-chaincode-go) | Go 链码接口，原 `shim` 包 |
| [fabric-contract-api-go](https://github.com/hyperledger/fabric-contract-api-go) | Go 合约编程接口 |
| [fabric-gateway](https://github.com/hyperledger/fabric-gateway) | 应用程序使用的客户端库 |
| [fabric-ca](https://github.com/hyperledger/fabric-ca) | 证书颁发机构 |
| [fabric-samples](https://github.com/hyperledger/fabric-samples) | 测试网络、示例链码和应用 |

### 阅读顺序

1. 从[核心过程](process/README.md)入手，沿着一笔交易了解各部分如何配合。Peer 和排序节点的程序入口分别是 `cmd/peer/main.go` 和 `cmd/orderer/main.go`。
2. 按需查阅各包的说明，从其中列出的入口函数继续阅读。
3. 对照 `integration` 中的测试，了解功能的实际用法。
