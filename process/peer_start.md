## Peer 节点启动过程

> 源码版本：Fabric v3.1.5

`peer node start` 由 `internal/peer/node/start.go#serve()` 实现，把账本、链码、Gossip 和对外服务依次组装起来。**Peer 恢复完全部通道后才开始处理请求**，因此通道多或需要重建数据库时，启动时间会明显变长。

下图列出启动的五个阶段，蓝色表示接口已经可用，虚线表示尚未就绪。

![Peer 启动时各接口何时可用](_images/peer_start.svg)

### 准备节点

1. 读取 `core.yaml`，并用 `CORE_` 开头的环境变量覆盖其中的配置。最终生效的全部配置会写入日志，可用于检查环境变量是否正确。
2. `newOperationsSystem()` 创建运维服务并立即启动，提供指标、健康检查，以及日志级别的查询和调整。它先于其他服务启动，因此启动期间也能访问。
3. 设置 gRPC 服务的 TLS、消息大小和并发限制。`initGrpcSemaphores()` 根据 `peer.limits.concurrency` 分别限制背书、区块分发和 Gateway 服务的并发请求数。
4. 从本地 MSP 取得签名身份。`common/crypto/expiration.go#TrackExpiration()` 检查身份证书和 TLS 证书的有效期，到期前一周记录警告日志。

### 打开存储

`core/ledger/ledgermgmt/ledger_mgmt.go#NewLedgerMgr()` 创建账本管理器，并由 `core/ledger/kvledger/kv_ledger_provider.go#NewProvider()` 打开各个数据库。这一步出错时，进程直接退出，常见原因如下：

* **目录已被占用。** 账本目录有文件锁，同一时间只能有一个 `peer node` 命令使用。
* **数据格式过旧。** v1.4 的数据需要先用 `peer node upgrade-dbs` 升级。
* **CouchDB 无法连接。** Peer 会重试，次数由 `maxRetriesOnStartup` 指定。

上次没有创建完成的账本，也在这一步清理。

### 准备链码环境

1. 创建监听客户端请求的 gRPC 服务器。端口此时已经打开，但还不处理请求。
2. `initGossipService()` 创建 Gossip 服务，见 [Gossip 和私有数据分发](gossip.md)。
3. 列出本地已安装的链码。
4. 准备 Docker 客户端和外部构建器。两者都没有配置时，节点无法启动。
5. 创建链码支持服务，并在单独的端口（默认 7052）启动，供链码连接。
6. 部署系统链码 `cscc`、`qscc` 和 `_lifecycle`。它们在 Peer 进程内运行，可以在 `chaincode.system` 中禁用。

已安装的用户链码在后台构建。各通道的账本打开后，在后台启动其中定义已提交且本组织已批准的链码，过程见 [链码启动过程](chaincode_start.md)。因此，节点开始服务时，部分链码可能还没有就绪。

### 恢复通道

`core/peer/peer.go#Peer.Initialize()` 逐个恢复本节点已加入的通道：

1. 打开账本。状态数据库或历史数据库落后时，根据区块文件补齐，见 [账本的存储和恢复](ledger.md)。
2. 读取最新的通道配置，创建 MSP 管理器、策略管理器等通道资源。如果配置要求的能力当前版本不支持，节点停止运行。
3. 创建交易验证器和临时存储。
4. `gossip/service/gossip_service.go#GossipService.InitializeChannel()` 启动该通道的 Gossip。示例配置中 `orgLeader` 为 true，因此节点随即开始从排序服务接收区块。
5. 把该通道的链码信息交给 Gossip，供服务发现使用。

**某个通道的账本无法打开或通道资源创建失败时，一般只记录错误日志，继续处理下一个。** 因此，进程启动成功不代表所有通道都可用。重启后，应使用 `peer channel list` 确认通道，或在日志中查找 `Failed to load`。

### 开始服务

1. 启用 `peer.discovery.enabled` 时，注册 [服务发现](discovery.md)。
2. 注册背书服务。请求先经过 `peer.handlers.authFilters` 中配置的过滤器。
3. 启用 `peer.gateway.enabled` 时，注册 Gateway 服务。Gateway 依赖服务发现，**服务发现没有启用时，Gateway 也不会启动**，日志中只有一条警告。
4. 注册快照服务。
5. 启动 gRPC 服务器，开始处理请求。

执行过 `peer node rollback` 或 `peer node reset` 后，节点要重新接收和处理被回退的区块。在账本恢复到原来的高度之前，`resetLoop()` 会使所有通道的背书请求都被拒绝，避免根据旧状态背书。`peer channel list` 也通过背书服务查询，这段时间同样不可用。

### 停止节点

节点收到 `SIGINT` 或 `SIGTERM` 后，先停止由它启动的链码，最多等待 5 秒，再退出。收到 `SIGUSR1` 时，把所有 goroutine 的调用栈写入日志，然后继续运行，可用于分析没有响应的问题。这些信号处理函数在通道全部恢复后才注册，因此不能用来分析启动过程中的停顿。

### 判断节点是否就绪

运维服务的 `/healthz` 只检查 Docker 和 CouchDB 是否可用，在通道恢复完成前就可能返回正常。因此，应同时确认：

* 日志中已经出现 `Started peer with ID`，表示通道恢复过程已结束；
* `peer channel list` 执行成功并包含预期的通道，表示节点已经开始处理请求；
* 各通道的区块高度与其他节点接近，有新交易时继续增长。

### 与早期版本的差异

* **v2.5：** 启动过程基本相同，另外部署系统链码 `lscc`。Gateway 直接调用背书服务，不经过过滤器。
* **v1.4：** 没有 Gateway、快照和外部构建器，使用 `lscc` 管理链码。

v1.4 的代码见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/tree/v1.4)。
