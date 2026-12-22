# sampleconfig

> 源码版本：Fabric v3.1.5

`sampleconfig` 目录包含示例配置，也用于测试。**其中的证书和私钥是公开的，不能用于生产环境。**

| 文件 | 用途 |
|---|---|
| `sampleconfig/core.yaml` | Peer 和 `peer` 命令的配置 |
| `sampleconfig/orderer.yaml` | 排序节点的配置 |
| `sampleconfig/configtx.yaml` | 通道配置，供 `configtxgen` 使用 |
| `sampleconfig/msp` | 示例 MSP 目录 |

程序从环境变量 `FABRIC_CFG_PATH` 指定的目录读取配置，没有指定时依次查找当前目录和 `/etc/hyperledger/fabric`。

环境变量可以覆盖配置文件中的值，由前缀和配置项的路径组成。例如，`CORE_PEER_LOCALMSPID` 对应 `core.yaml` 的 `peer.localMspId`，`ORDERER_GENERAL_LISTENPORT` 对应 `orderer.yaml` 的 `General.ListenPort`。

### core.yaml

| 部分 | 内容 |
|---|---|
| `peer` | 监听地址、TLS、MSP、Gossip 和 Gateway |
| `vm` | 连接 Docker 的方式 |
| `chaincode` | 链码构建器、超时时间和系统链码 |
| `ledger` | 状态数据库、历史数据库和私有数据 |
| `operations`、`metrics` | 运维接口和监控 |

### orderer.yaml

| 部分 | 内容 |
|---|---|
| `General` | 监听地址、TLS、MSP 和集群通信 |
| `FileLedger` | 区块的存储位置 |
| `Admin`、`ChannelParticipation` | `osnadmin` 使用的管理接口 |
| `Consensus` | 共识数据的存储位置 |
| `Operations`、`Metrics` | 运维接口和监控 |

### configtx.yaml

`Organizations`、`Capabilities`、`Application`、`Orderer` 和 `Channel` 定义可复用的配置，`Profiles` 将它们组合成完整的通道配置。创建应用通道时，可以参考 `SampleAppChannelEtcdRaft` 和 `SampleAppChannelSmartBft`。

节点启动后，通道配置保存在账本中，修改 `configtx.yaml` 不会影响已有的通道。

1.4 及更早版本的说明见 [附录](../legacy/README.md)。
