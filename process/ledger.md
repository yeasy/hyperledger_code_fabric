## 账本的存储和恢复

> 源码版本：Fabric v3.1.5

每个通道在 Peer 上有一个独立的账本，由多种存储组成。**区块文件和私有数据库是数据的来源，其余存储一般可以由它们重建。** 通过快照加入的通道除外，因为本节点没有快照之前的区块。写入账本的顺序见 [Peer 提交区块过程](peer_commit.md)，本章说明数据如何保存、查询和恢复。

下图以提交区块 99 时停机为例，说明重新启动后各存储从哪里补齐。

![写入中途停机后，各存储的恢复方式](_images/ledger_stores.svg)

### 存储位置

默认情况下，账本位于 `peer.fileSystemPath` 下的 `ledgersData` 目录，由 `core/ledger/kvledger/ledger_filepath.go` 定义：

| 目录 | 内容 |
|---|---|
| `chains/chains/<通道>` | 区块文件，达到 64 MiB 时换用新文件 |
| `chains/index` | 区块索引 |
| `stateLeveldb` | 状态数据库，使用 CouchDB 时不在这里 |
| `historyLeveldb` | 历史数据库 |
| `pvtdataStore` | 私有数据库 |
| `configHistory` | 私有数据集合的配置历史 |
| `bookkeeper` | 私有数据的到期时间、快照请求等记录 |

除区块文件外，本地存储都使用 GoLevelDB。各通道的数据保存在同一个数据库中，用键的前缀区分。

### 区块文件

`common/ledger/blkstorage/blockfile_mgr.go#blockfileMgr.addBlock()` 检查区块编号和前一个区块的哈希，把区块追加到当前文件，再更新索引。

索引记录每个区块和每笔交易在文件中的位置，支持按以下方式查找：

* 区块编号；
* 区块哈希；
* 交易 ID，同时可以得到验证码；
* 区块编号和交易序号。

检查交易 ID 是否重复，也是通过查询该索引完成的。

### 状态数据库

`core/ledger/kvledger/txmgmt/statedb/statedb.go#VersionedDB` 定义状态数据库的接口。每条记录包括命名空间、键、值、版本和元数据：

* **命名空间** 通常是链码名称，因此不同链码的键互不影响；
* **版本** 由写入该键的区块编号和交易序号组成，用于检查读写冲突；
* **元数据** 保存键级背书策略等信息。

私有数据使用单独的命名空间：`<链码>$$p<集合>` 保存原文，`<链码>$$h<集合>` 保存哈希。**通道中的所有 Peer 都有哈希，只有集合成员才有原文。**

#### 选择数据库

`ledger.state.stateDatabase` 指定使用哪种数据库：

| | GoLevelDB | CouchDB |
|---|---|---|
| 运行方式 | 嵌入 Peer 进程 | 独立进程，通过 HTTP 访问 |
| 富查询 | 不支持 | 支持，值必须是 JSON |
| 对键的限制 | 非空的 UTF-8 字符串 | 非空的 UTF-8 字符串，且不能以 `_` 开头 |
| 适用场景 | 按键或键的范围查询 | 需要按字段查询 |

只需要按键查询时，应选择 GoLevelDB。使用 CouchDB 时，每个命名空间对应一个数据库，Peer 用批量读写和缓存（`cacheSize`）减少访问次数。

富查询应当建立索引。索引文件放在链码包的 `META-INF/statedb/couchdb/indexes` 目录，由 `core/ledger/kvledger/txmgmt/privacyenabledstate/db.go#DB.HandleChaincodeDeploy()` 创建。创建的条件是链码已在本节点安装、本组织已批准，并且链码定义已提交。创建失败时只记录日志，不影响链码运行。

**富查询不能防止幻读**，原因见 [Peer 提交区块过程](peer_commit.md)。如果交易要根据富查询的结果写入数据，应由链码另外保证结果有效。

不能直接修改 CouchDB 中的数据，否则会造成各 Peer 的状态不一致。

### 历史数据库

历史数据库只记录某个键在哪些交易中被修改，**不保存具体的值**。链码调用 `GetHistoryForKey` 时，Peer 先从历史数据库找到交易的位置，再从区块文件读取当时写入的值，按从新到旧的顺序返回。

使用时需要注意：

* 只记录有效交易的公开写入，不包括私有数据和元数据；
* 查询结果不写入读集，提交时不会检查是否变化，因此不应根据历史记录决定写入的内容；
* 关闭 `ledger.history.enableHistoryDatabase` 后，不能查询历史。

### 私有数据库

`core/ledger/pvtdatastorage/store.go#Store.Commit()` 按区块保存私有数据的原文，同时记录缺少哪些数据，供后台补齐。

私有数据通过以下两种方式删除：

* **到期删除：** 集合的 `blockToLive` 大于 0 时，数据在写入后再经过这么多个区块就会到期，`0` 表示永久保存；
* **主动清除：** 链码调用 `PurgePrivateData`，要求通道启用 `V2_5` 应用能力。

两种方式都会在提交区块时从状态数据库删除数据，再由后台任务从私有数据库删除。后台任务每隔 `purgeInterval` 个区块运行一次，默认为 100 个。**区块中的哈希不会删除**，因此仍可证明数据曾经存在。

### 启动时恢复

一个区块要依次写入多个存储，中途停机会使它们的高度不一致。`core/ledger/kvledger/kv_ledger.go#newKVLedger()` 打开账本时调用 `recoverDBs()`：

1. 比较状态数据库、历史数据库与区块文件的高度。
2. 落后时，从区块文件读取缺少的区块，重新写入。私有数据从私有数据库读取。
3. 超过区块文件的高度时，拒绝打开该账本，并提示删除相应的数据库。这通常是因为使用 CouchDB 时，`peer node rollback` 或 `reset` 不会删除其中的状态数据库，需要手动删除。Peer 仍会启动，但不能使用该通道。

重建状态数据库也使用这一过程：`peer node rebuild-dbs` 删除可以重建的存储，下次启动时从头处理全部区块。区块较多时，耗时较长。如果有通道是通过快照加入的，该命令会拒绝执行，因为本节点没有快照之前的区块；`peer node reset` 和 `peer node rollback` 也是如此。

### 快照

快照保存通道在某个区块时的状态，新的 Peer 可以用它加入通道，见 [Peer 加入通道](channel_join.md)。以下命令在指定区块提交后生成快照。区块编号为 0 或不指定时，使用最新区块；小于最新区块编号时，请求会被拒绝：

```bash
peer snapshot submitrequest -c mychannel -b 1000 --peerAddress peer0.org1.example.com:7051
```

Peer 启用 TLS 时，还需要用 `--tlsRootCertFile` 指定 TLS 根证书。

`core/ledger/kvledger/snapshot_mgmt.go#kvLedger.processSnapshotMgmtEvents()` 协调快照和区块提交。**生成快照期间，该通道暂停提交区块**，但仍可以背书和查询。因此，应在负载较低时生成，或使用专门的 Peer。

`core/ledger/kvledger/snapshot.go#kvLedger.generateSnapshot()` 先写入临时目录，完成后再移到 `ledger.snapshots.rootDir` 下的 `completed/<通道>/<区块编号>` 目录，主要文件如下：

| 文件 | 内容 |
|---|---|
| `txids.data` | 全部交易 ID，用于检查重复 |
| `public_state.data` | 公开状态 |
| `private_state_hashes.data` | 私有数据的哈希 |
| `confighistory.data` | 私有数据集合的配置历史 |
| `_snapshot_signable_metadata.json` | 通道名称、区块信息和各文件的哈希 |

快照不包含区块、历史记录和私有数据原文。各组织对同一区块生成的快照可以相互比较，哈希一致说明状态相同。元数据中包含状态数据库的类型，因此只应比较使用同一种数据库的 Peer。

### 与早期版本的差异

* **v2.5：** 存储结构基本相同。`PurgePrivateData` 从 v2.5 开始提供。
* **v1.4：** 没有快照。状态数据库、历史数据库和区块索引的格式不同，从 v1.4 升级到 v2.x 时，需要执行 `peer node upgrade-dbs`，再由 Peer 重建。
