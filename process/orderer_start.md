## Orderer 节点启动过程

> 源码版本：Fabric v3.1.5

`orderer` 命令的入口是 `cmd/orderer/main.go`，它只调用 `orderer/common/server/main.go#Main()`。下图列出启动的五个阶段，蓝色表示接口已经可用，虚线表示还不处理请求。

![排序节点启动时各接口何时可用](_images/orderer_common_server_Start.svg)

命令行支持两个子命令：`start` 启动节点，也是默认命令；`version` 输出版本信息。

### 准备节点

1. `orderer/common/localconfig/config.go#Load()` 读取 `orderer.yaml`，并用 `ORDERER_` 开头的环境变量覆盖其中的配置。`initializeLogging()` 随后设置日志。
2. `loadLocalMSP()` 加载本地 MSP，取得默认签名身份。节点用它对区块签名。
3. `newOperationsSystem()` 创建运维服务，提供指标、健康检查、日志级别和版本查询。
4. `initializeServerConfig()` 整理 TLS、心跳、消息大小等参数，`initializeGrpcServer()` 创建监听客户端请求的 gRPC 服务器。此时还没有开始接收请求。

### 打开账本

`createLedgerFactory()` 创建账本工厂，用于打开各通道的账本。

**v3.x 不再支持系统通道。** 节点根据 `General.BootstrapMethod` 决定后续动作：

* `none`（默认值）：调用 `verifyNoSystemChannel()` 和 `verifyNoSystemChannelJoinBlock()`，确认账本和待加入的通道中都没有系统通道，否则停止启动；
* `file`：直接报错退出。早期版本用这种方式从创世区块创建系统通道。

因此，仍有系统通道的网络必须先移除系统通道，再升级到 v3.x。

### 准备集群通信

排序节点之间也通过 gRPC 通信，要求双向 TLS。`reuseListener()` 决定监听方式：

* `General.Cluster` 没有配置监听参数时，与客户端请求共用监听端口，这时必须启用 TLS；
* 配置了监听参数时，`configureClusterListener()` 单独创建服务器。监听地址、端口、服务器证书和私钥这四项必须同时配置。

随后，`common/crypto/expiration.go#TrackExpiration()` 检查节点身份证书的有效期，启用 TLS 时还检查服务端和集群客户端的 TLS 证书，在到期前一周记录警告日志。

### 恢复通道

`initializeMultichannelRegistrar()` 创建通道管理器 `Registrar`，并注册两种共识插件：

* `etcdraft`，由 `orderer/consensus/etcdraft/consenter.go#New()` 创建；
* `BFT`，由 `orderer/consensus/smartbft/consenter.go#New()` 创建。

`orderer/common/multichannel/registrar.go#Registrar.Initialize()` 随后恢复本节点已加入的通道：

1. `loadJoinBlocks()` 读取尚未处理完的加入请求。节点加入通道时，会先保存加入区块（join block），加入完成后再删除。中途停机后，可据此继续。
2. `discoverLedgers()` 找出已有账本，清理没有加入区块的空账本。
3. `initAppChannels()` 检查每个通道的配置区块。本节点在共识节点列表中时，创建 `ChainSupport`；否则创建跟随者。使用后续配置区块加入、尚未追上的共识节点，也先创建跟随者，追上后再切换为共识节点。
4. `startChannels()` 启动全部通道。

**这一步可以没有任何通道。** 首次启动的节点通常如此，之后再通过管理服务加入通道，见 [创建通道](channel_create.md)。

### 对外提供服务

1. `newAdminServer()` 创建管理服务，注册通道参与 API（`/participation/v1/`），示例配置中监听 `127.0.0.1:9443`。`osnadmin` 命令访问的就是该接口。
2. `NewServer()` 创建处理 `Broadcast` 和 `Deliver` 请求的对象。
3. 使用单独的集群监听端口时，启动集群服务器。
4. `General.Throttling.Rate` 大于 0 时，启用 `ThrottlingAtomicBroadcast` 限流。该值是每秒提交交易的总上限，在活跃的客户端之间平分，也在组织之间平分。限流依赖客户端证书，因此只对使用双向 TLS 的连接生效。
5. 注册 `AtomicBroadcast` 服务，启动 gRPC 服务器，开始处理请求。

### 与早期版本的差异

* **v2.5：** 支持 `file` 启动方式和系统通道，注册了 `etcdraft`、`solo`、`kafka` 共识插件，没有提交限流。
* **v1.4：** 启动时必须有系统通道，没有管理服务和通道参与 API。

v1.4 的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/orderer_start.md)。
