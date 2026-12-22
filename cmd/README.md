# cmd

> 源码版本：Fabric v3.1.5

`cmd` 目录包含各可执行程序的入口，除 `common` 外，每个子目录对应一个程序。入口主要负责解析命令行，具体实现大多位于 `internal` 目录；`cryptogen` 的生成流程则在 `cmd/cryptogen/main.go` 中。

| 程序 | 用途 | 实现 |
|---|---|---|
| `peer` | Peer 节点和管理命令 | [`internal/peer`](../peer/README.md) |
| `orderer` | 排序节点 | [`orderer/common/server`](../orderer/README.md) |
| `osnadmin` | 管理排序节点的通道 | `internal/osnadmin` |
| `configtxgen` | 生成通道的创世区块 | `internal/configtxgen` |
| `configtxlator` | 转换配置格式，计算配置更新 | `internal/configtxlator` |
| `cryptogen` | 生成测试用的证书和密钥 | `cmd/cryptogen`、`internal/cryptogen` |
| `discover` | 查询服务发现信息 | `discovery/cmd` |
| `ledgerutil` | 比较快照，检查账本 | `internal/ledgerutil` |

### 常用工具

* **`configtxgen`** 读取 `configtx.yaml` 中的 profile，输出创世区块，用法见 [创建通道](../process/channel_create.md)。
* **`configtxlator`** 用于更新通道配置：先用 `proto_decode` 把配置转换为 JSON，修改后用 `proto_encode` 转换回来，再用 `compute_update` 计算差异。
* **`cryptogen`** 只适合测试。生产环境应使用 Fabric CA 或其他证书颁发机构。
* **`ledgerutil`** 用于排查各 Peer 的状态不一致：`compare` 比较两个快照，`identifytxs` 查找可能导致差异的交易，`verify` 检查账本的完整性。

1.4 及更早版本的说明见 [附录](../legacy/README.md)。
