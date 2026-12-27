# peer

> 源码版本：Fabric v3.1.5

`peer` 程序既是 Peer 节点，也是管理命令行工具。入口为 `cmd/peer/main.go`，**实现位于 `internal/peer`**，旧版本中位于 `peer` 目录。

### 子命令

| 子命令 | 用途 |
|---|---|
| `peer node` | 启动和维护节点 |
| `peer channel` | 加入通道、获取区块和更新通道配置，见 [Peer 加入通道](../process/channel_join.md) |
| `peer lifecycle chaincode` | 管理链码，见 [打包和安装链码](../process/cc_install.md) |
| `peer chaincode` | [调用](../process/cc_invoke.md)和[查询](../process/cc_query.md)链码 |
| `peer snapshot` | 请求生成账本快照 |
| `peer version` | 显示版本 |

`peer channel` 和 `peer chaincode` 通过 `InitCmdFactory()` 建立子命令所需的连接。例如，`peer chaincode query` 只连接 Peer，`peer chaincode invoke` 还要连接排序节点。需要签名的客户端命令都读取本地 MSP 作为签名身份。因此，**命令以哪个身份执行，由 `core.yaml` 或环境变量中的 MSP 目录决定。**

### 启动节点

`peer node start` 由 `internal/peer/node/start.go#serve()` 实现，主要步骤如下，详见 [Peer 节点启动过程](../process/peer_start.md)：

1. 读取配置，启动日志和运维服务。
2. 创建账本管理器、gRPC 服务和 Gossip 服务。
3. 创建链码运行环境，部署系统链码。
4. `core/peer/peer.go#Peer.Initialize()` 打开已加入通道的账本，恢复各个通道，开始接收区块。
5. 注册并启动对外服务。

节点对外提供以下 gRPC 服务：

| 服务 | 用途 |
|---|---|
| `Endorser` | 处理交易提案 |
| `Gateway` | 供应用程序提交交易 |
| `Deliver` | 分发区块和事件 |
| `Discovery` | 服务发现 |
| `Gossip` | 与其他 Peer 通信 |
| `Snapshot` | 生成账本快照 |

供链码连接的 `ChaincodeSupport` 服务使用单独的监听地址。

### 维护账本

以下命令必须在节点停止后执行：

* `peer node rebuild-dbs`：删除状态数据库等，下次启动时根据区块文件重建；
* `peer node rollback`：把一个通道回退到指定的区块；
* `peer node reset`：把所有通道回退到创世区块；
* `peer node unjoin`：退出通道，删除其数据；
* `peer node upgrade-dbs`：升级数据库格式。

只要节点上有一个通道是通过快照加入的，`rebuild-dbs`、`rollback` 和 `reset` 就会拒绝执行。

1.4 及更早版本的说明见 [附录](../legacy/README.md)。
