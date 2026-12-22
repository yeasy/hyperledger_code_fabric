# orderer

> 源码版本：Fabric v3.1.5

`orderer` 目录实现排序节点：接收交易，确定顺序，生成区块，再分发给 Peer。**排序节点不执行交易，也不检查背书。** 整体过程见 [排序服务的核心原理和工作过程](../process/orderer_workflow.md)。

### 公共部分

| 包 | 功能 | 详细分析 |
|---|---|---|
| `orderer/common/server` | 启动节点 | [启动过程](../process/orderer_start.md) |
| `orderer/common/broadcast` | 接收交易 | [Broadcast 调用](../process/orderer_broadcast.md) |
| `orderer/common/msgprocessor` | 检查交易的大小、签名和权限 | [Broadcast 调用](../process/orderer_broadcast.md) |
| `orderer/common/multichannel` | 管理多个通道，写入区块 | [处理排序后的消息](../process/orderer_consume_msg.md) |
| `orderer/common/blockcutter` | 按数量和大小切分区块 | [处理排序后的消息](../process/orderer_consume_msg.md) |
| `orderer/common/channelparticipation` | 加入和移除通道的 HTTP 接口 | [创建通道](../process/channel_create.md) |
| `orderer/common/follower` | 跟随者，只同步区块，不参与共识 | [创建通道](../process/channel_create.md) |
| `orderer/common/cluster` | 排序节点之间的通信 | [启动过程](../process/orderer_start.md) |
| `orderer/common/throttle` | 限制客户端的请求速率 | [Broadcast 调用](../process/orderer_broadcast.md) |

### 共识

`orderer/consensus/consensus.go` 定义共识插件的接口：

* `Consenter`：为通道创建 `Chain`；
* `Chain`：一个通道的共识实例。`Order()` 接收普通交易，`Configure()` 接收配置交易；
* `ConsenterSupport`：供共识插件使用的功能，例如切分、签名和写入区块。

目前有两种实现：

* **`etcdraft`：** 采用 Raft 协议，容忍少于半数的节点停机，不防范恶意节点；
* **`smartbft`：** 采用 SmartBFT 协议，容忍少于三分之一的节点作恶，从 v3.0 开始提供，要求通道启用 `V3_0` 能力。

Solo 和 Kafka 已在 v3.0 中移除。

1.4 及更早版本的说明见 [附录](../legacy/README.md)。
