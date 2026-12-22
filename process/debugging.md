## 调试和排查

> 源码版本：Fabric v3.1.5

阅读源码时，最好能跟踪一笔真实交易的执行过程；排查问题时，则要先确定问题出在哪个阶段。本章介绍如何编译和调试 Fabric，以及如何用日志和指标定位问题。

### 编译和测试

`make native` 编译全部主要程序，结果位于 `build/bin`。只编译一个程序时，指定名称即可：

```bash
make peer
```

Fabric 的依赖都在 `vendor` 目录中，编译时不需要下载。修改代码后，先运行相关包的单元测试：

```bash
go test ./core/ledger/kvledger/...
```

部分测试需要 Docker，例如 CouchDB 的测试会启动容器。

集成测试位于 `integration` 目录，每个子目录对应一类场景。它们启动真实的 Peer 和排序节点，**是了解完整流程的最好示例**：

| 目录 | 场景 |
|---|---|
| `integration/e2e` | 创建通道、部署链码和提交交易 |
| `integration/lifecycle` | 链码生命周期 |
| `integration/raft` | Raft 排序服务，包括增减共识节点 |
| `integration/smartbft` | SmartBFT 排序服务 |
| `integration/pvtdata` | 私有数据的分发和补齐 |
| `integration/gateway` | 通过 Gateway 提交交易 |

运行其中一类测试：

```bash
make integration-test INTEGRATION_TEST_SUITE=raft
```

首次运行时会构建并拉取镜像，需要较长时间。

### 单步调试

[Delve](https://github.com/go-delve/delve) 是 Go 语言的调试器。编译时关闭优化和内联，否则断点位置和变量的值可能不准确：

```bash
go build -gcflags="all=-N -l" -o build/bin/peer ./cmd/peer
```

这样编译的程序没有版本号。按示例配置以 Docker 方式构建 Go 链码时，它会使用标签为 `latest` 的 `fabric-ccenv` 和 `fabric-baseos` 镜像，需要事先准备。

再用 `dlv exec` 启动程序，`--` 之后是程序自己的参数：

```bash
dlv exec build/bin/peer -- node start
```

`FABRIC_CFG_PATH` 环境变量指定配置文件所在的目录。可以从以下函数开始设置断点：

| 过程 | 函数 | 相关章节 |
|---|---|---|
| 接收提案 | `core/endorser/endorser.go#Endorser.ProcessProposal()` | [背书](peer_endorse.md) |
| 执行链码 | `core/chaincode/handler.go#Handler.Execute()` | [链码执行](peer_callChaincode.md) |
| 接收交易 | `orderer/common/broadcast/broadcast.go#Handler.ProcessMessage()` | [Broadcast](orderer_broadcast.md) |
| 写入普通区块 | `orderer/common/multichannel/blockwriter.go#BlockWriter.WriteBlock()` | [排序后的处理](orderer_consume_msg.md) |
| 验证和提交区块 | `gossip/privdata/coordinator.go#coordinator.StoreBlock()` | [提交区块](peer_commit.md) |
| 更新通道配置 | `common/configtx/validator.go#ValidatorImpl.ProposeConfigUpdate()` | [配置更新](config_update.md) |

程序停在断点时，其他节点仍在运行，可能出现背书超时或 Raft 重新选举。调试排序服务时，使用单个排序节点可以减少干扰。

调试链码时，可以用 `peer node start --peer-chaincodedev` 以开发模式启动 Peer。此时由开发者自己启动链码，可以直接在调试器中运行，不必每次重新打包。**该模式要求关闭 TLS，只能用于开发。**

### 调整日志级别

`FABRIC_LOGGING_SPEC` 环境变量指定日志级别，可以为不同模块设置不同级别。例如，默认为 `info`，背书和链码为 `debug`：

```bash
export FABRIC_LOGGING_SPEC=info:endorser,chaincode=debug
```

模块名称显示在每行日志的方括号中，对应源码中创建日志对象时使用的名称。常用模块如下：

| 问题 | 模块 |
|---|---|
| 背书和链码 | `endorser`、`chaincode`、`dockercontroller` |
| 交易验证 | `committer.txvalidator`、`vscc`、`validation` |
| 账本 | `kvledger`、`lockbasedtxmgr`、`statecouchdb` |
| 私有数据 | `gossip.privdata`、`pvtdatastorage`、`transientstore` |
| 策略 | `policies`、`cauthdsl` |
| 排序服务 | `orderer.common.broadcast`、`orderer.consensus.etcdraft`、`orderer.consensus.smartbft` |

节点运行期间，可以通过运维服务修改级别，不需要重启：

```bash
curl -X PUT -d '{"spec":"info:gossip.privdata=debug"}' http://127.0.0.1:9443/logspec
```

这样修改的级别在重启后失效。运维服务启用 TLS 时，访问 `/logspec` 和 `/metrics` 必须提供由 `clientRootCAs` 签发的客户端证书。

### 运维服务

`core/operations/system.go#System` 提供以下接口。在示例配置中，Peer 监听 9443 端口，排序节点监听 8443 端口：

| 接口 | 用途 |
|---|---|
| `/logspec` | 查询和修改日志级别 |
| `/healthz` | Peer 检查所用的 Docker 和 CouchDB 是否可用，排序节点没有检查项 |
| `/metrics` | Prometheus 格式的指标，要求 `metrics.provider` 设为 `prometheus` |
| `/version` | 查询版本 |

定位性能问题时，可以先查看以下指标：

| 指标 | 含义 |
|---|---|
| `endorser_proposal_duration` | 处理提案的时间 |
| `broadcast_validate_duration` | 排序节点检查一笔交易的时间 |
| `broadcast_enqueue_duration` | 通过检查后，把交易提交给共识模块的时间 |
| `ledger_block_processing_time` | 检查读写冲突并准备更新的时间，不是提交区块的总时间 |
| `ledger_blockstorage_and_pvtdata_commit_time` | 写入区块和私有数据的时间 |
| `ledger_statedb_commit_time` | 更新状态数据库的时间 |
| `gossip_privdata_fetch_duration` | 获取缺少的私有数据的时间 |
| `ledger_transaction_count` | 交易数量，按验证码分类 |

Peer 每提交一个区块，也会在日志中记录总时间和各阶段的耗时：

```text
[mychannel] Committed block [12] with 10 transaction(s) in 35ms
(state_validation=5ms block_and_pvtdata_commit=12ms state_commit=15ms) commitHash=[...]
```

### 分析 CPU 和阻塞

把 `peer.profile.enabled` 设为 true 后，Peer 在 6060 端口提供 Go 的 pprof 接口。以下命令采集 30 秒的 CPU 数据：

```bash
go tool pprof "http://127.0.0.1:6060/debug/pprof/profile?seconds=30"
```

排序节点对应的配置是 `General.Profile.Enabled`。**该接口没有访问控制，示例配置又监听所有网络地址**，在生产环境启用时应改为只监听本机。

节点没有响应时，可以发送 `SIGUSR1` 信号。节点会把所有 goroutine 的调用栈写入日志，然后继续运行。节点启动时，恢复全部通道后才响应该信号。

### 按阶段定位问题

一笔交易没有得到预期结果时，先确认它停在哪个阶段：

| 现象 | 可能的阶段 | 下一步 |
|---|---|---|
| 没有得到背书 | 背书 | 查看背书节点的 `endorser` 日志和链码日志 |
| 背书结果不一致 | 背书 | 检查链码是否使用了时间、随机数等不确定的数据，各节点区块高度是否相同 |
| 排序节点返回错误 | 排序 | 根据状态码查看 [Broadcast 的返回状态](orderer_broadcast.md) |
| 交易已进入区块但无效 | 验证 | 根据 [验证码](peer_commit.md) 判断原因 |
| 区块高度不再增长 | 接收或提交区块 | 比较各 Peer 与排序节点的高度，查看是否在等待私有数据 |
| 各 Peer 的数据不同 | 账本 | 比较同一区块的 `commitHash` |

提交哈希由前一个区块的提交哈希、验证结果和状态更新计算得出。因此，哈希不同时，应找到第一个不同的区块。哈希相同只说明处理结果一致，不能排除状态数据库后来损坏或被修改。

要直接比较状态，可以在各 Peer 上对同一区块生成 [快照](ledger.md)，应选择各 Peer 都还没有提交的区块编号。再用 `ledgerutil compare` 找出不同的键，用 `ledgerutil identifytxs` 查找写入这些键的交易。

### 与早期版本的差异

* **v2.5：** 方法基本相同，没有 `integration/smartbft`。`ledgerutil` 的 `compare` 从 v2.4 开始提供，`identifytxs` 和 `verify` 从 v2.5 开始提供。
* **v1.4：** 从 v1.4 起提供运维服务和 `FABRIC_LOGGING_SPEC`，没有 `ledgerutil`。
