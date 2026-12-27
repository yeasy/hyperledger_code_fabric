# core

> 源码版本：Fabric v3.1.5

`core` 目录实现 Peer 的核心功能，是主仓库中代码最多的部分，约 6 万行。

| 包 | 功能 | 详细分析 |
|---|---|---|
| `endorser` | 处理交易提案 | [Peer 提案背书过程](../process/peer_endorse.md) |
| `chaincode` | 启动链码，处理链码消息 | [链码执行过程](../process/peer_callChaincode.md) |
| `chaincode/lifecycle` | 管理链码定义 | [批准和提交链码定义](../process/cc_instantiate.md) |
| `container` | 构建和运行链码 | [链码启动过程](../process/chaincode_start.md) |
| `committer/txvalidator` | 验证区块中的交易 | [Peer 提交区块过程](../process/peer_commit.md) |
| `ledger` | 账本 | 见下文 |
| `peer` | 管理通道资源 | [Peer 加入通道](../process/channel_join.md) |
| `deliverservice` | 从排序服务拉取区块 | [Peer 提交区块过程](../process/peer_commit.md) |
| `scc` | 系统链码 `cscc` 和 `qscc` | [Peer 加入通道](../process/channel_join.md) |
| `aclmgmt` | 访问控制，把资源映射到策略 | 见下文 |
| `handlers` | 可替换的认证、背书和验证插件 | [Peer 提案背书过程](../process/peer_endorse.md) |
| `transientstore` | 临时保存背书时产生的私有数据 | [Peer 提交区块过程](../process/peer_commit.md) |

### 账本

`core/ledger/ledger_interface.go#PeerLedger` 定义账本接口，由 `core/ledger/kvledger/kv_ledger.go#kvLedger` 实现。每个通道有一个独立的账本，包括：

* 区块文件，保存本节点已提交的区块；
* 状态数据库，保存每个键的最新值和版本，可选 GoLevelDB 或 CouchDB；
* 历史数据库，记录哪些交易修改过某个键，不保存具体的值；
* 私有数据库，保存本组织有权访问的私有数据。

状态数据库和历史数据库都可以根据区块文件重建。通过快照加入的通道缺少早期区块，因此不能重建。详见[账本的存储和恢复](../process/ledger.md)。

### 访问控制

`core/aclmgmt` 根据资源名称检查请求者的权限，例如 `peer/Propose` 对应提交提案。先查找通道配置中的 ACL，没有时使用 `core/aclmgmt/defaultaclprovider.go` 中的默认策略。安装链码、加入通道等本地管理操作始终使用默认策略，不受通道配置影响。

1.4 及更早版本的说明见 [附录](../legacy/README.md)。
