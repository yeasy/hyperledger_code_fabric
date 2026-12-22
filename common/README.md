# common

> 源码版本：Fabric v3.1.5

`common` 目录包含 Peer 和排序节点共用的代码，核心是通道配置和策略。

### 通道配置

* **`channelconfig`** 解析通道配置。`common/channelconfig/bundle.go#NewBundle()` 把配置转换为一组可以直接使用的资源，包括策略管理器、MSP 管理器，以及应用和排序两部分配置。配置更新后，用新的 `Bundle` 整体替换。
* **`configtx`** 验证配置更新。`common/configtx/validator.go#ValidatorImpl.ProposeConfigUpdate()` 找出修改的配置项，检查是否满足各项的修改策略（`mod_policy`），再生成新的配置。
* **`capabilities`** 定义通道能力。节点不支持通道要求的能力时，会停止运行，以免处理结果与其他节点不一致。

### 策略

* **`policies`** 用树状结构管理策略，路径与通道配置的层次一致，例如 `/Channel/Application/Writers`。隐式元策略（ImplicitMeta）汇总下一级各组中指定名称的策略，如 `MAJORITY Admins`。
* **`cauthdsl`** 实现签名策略，根据签名者的身份判断是否满足条件。
* **`policydsl`** 解析策略表达式，例如 `AND('Org1MSP.member','Org2MSP.member')`。

`common/policies/policy.go#PolicyLogger.EvaluateSignedData()` 是检查签名的常用入口。

配置更新和策略检查的完整过程见[通道配置更新和策略检查](../process/config_update.md)。

### 区块

* **`ledger/blkstorage`** 把区块追加到文件，并建立索引，由 `common/ledger/blkstorage/blockstore.go#BlockStore` 提供读写接口。Peer 和排序节点都使用它。
* **`deliver`** 实现区块分发。`common/deliver/deliver.go#Handler.Handle()` 处理客户端请求，过程见 [Deliver 调用](../process/orderer_deliver.md)。
* **`deliverclient`** 是从排序节点拉取区块的客户端，供 Peer 和排序节点使用，见 [Peer 提交区块过程](../process/peer_commit.md)。

### 其他

`common/crypto` 检查证书有效期，生成随机数；`common/fabhttp` 提供运维接口使用的 HTTP 服务；`common/viperutil` 读取配置文件。

日志（flogging）和监控（metrics）已移到 `fabric-lib-go`，原先位于 `common` 下的 `configtxgen`、`configtxlator` 和 `cryptogen` 已移到 [`internal`](../cmd/README.md)。

1.4 及更早版本的说明见 [附录](../legacy/README.md)。
