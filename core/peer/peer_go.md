### peer.go

> 源码版本：Fabric 1.4 及更早版本

管理 Peer 加入的通道（代码中称为 chain）：创建和恢复通道，保存每个通道的账本、配置等资源，供其他模块使用。

#### 主要结构

chainSupport 保存通道的资源，包括配置和账本。

```go
type chainSupport struct {
	bundleSource *channelconfig.BundleSource
	channelconfig.Resources
	channelconfig.Application
	ledger ledger.PeerLedger
}
```

主要方法包括：

* Apply：验证新的通道配置，如果有效则更新当前配置，并通知 gossip 等模块。如果 Peer 不支持配置中要求的能力（capability），会触发 panic。
* Ledger：返回通道的账本。
* GetMSPIDs：返回通道中应用组织的 MSP ID 列表。
* Sequence：返回当前配置的序列号。
* Reader：返回账本的读取器，供 deliver 服务使用。
* Errored：Peer 侧总是返回 nil，表示不会报告错误。

所有通道保存在 chains 变量中，以通道 ID 为键。

```go
// chain is a local struct to manage objects in a chain
type chain struct {
	cs        *chainSupport
	cb        *common.Block
	committer committer.Committer
}

// chains is a local map of chainID->chainObject
var chains = struct {
	sync.RWMutex
	list map[string]*chain
}{list: make(map[string]*chain)}
```

#### Initialize

`peer node start` 启动节点时调用，用本地账本恢复 Peer 已经加入的所有通道。

* 创建信号量，限制并行验证交易的数量。数量由 `peer.validatorPoolSize` 指定，默认为 CPU 核数。
* 初始化账本管理器，取出所有账本的 ID。
* 对每个账本，依次打开账本、读取最新的配置区块、调用 `createChain()` 创建通道，并在通道上部署系统链码。某个通道失败时，记录错误并继续处理下一个。

#### CreateChainFromBlock

Peer 加入新通道时调用。用创世区块创建账本，然后调用 `createChain()`。

#### getCurrConfigBlockFromLedger

从账本中读取最新的配置区块。

* 从账本中取出最后一个区块。
* 从该区块的元数据中获得最新配置区块的编号，取出该区块。

#### createChain

用账本和配置区块创建通道，过程如下：

* 从状态数据库读取通道配置。v1.1 之前的 Peer 没有把配置保存到状态数据库，因此读取不到时，从配置区块中提取。
* 创建 chainSupport，并注册配置更新时的回调函数，用来更新 gossip、TLS 根证书和 MSP 等。
* 创建交易验证器（TxValidator）和提交器（Committer）。
* 打开临时存储（transient store），用于保存还没有提交的私有数据。
* 调用 gossip 服务的 `InitializeChannel()`，开始在通道内传播和获取区块。
* 将通道加入 chains。
