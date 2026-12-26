## Orderer 节点 Broadcast 请求的处理

> 源码版本：Fabric v3.1.5

客户端通过 `Broadcast` 接口向排序节点提交交易或通道配置更新。请求和响应都通过双向 gRPC 流传输，客户端可以连续发送多条消息。

入口是 `orderer/common/server/server.go`，它把流交给 `orderer/common/broadcast/broadcast.go#Handler.Handle()`。后者逐条读取消息，调用 `Handler.ProcessMessage()` 处理，再返回结果，如下图所示。红色为各步失败时返回的状态码。

![一条 Broadcast 消息的检查和去向](_images/orderer_common_broadcast.svg)

### 查找通道

`orderer/common/multichannel/registrar.go#Registrar.BroadcastChannelSupport()` 根据通道头中的通道 ID 找到 `ChainSupport`，再由 `ClassifyMsg()` 区分消息类型：

| 通道头类型 | 处理方式 |
|---|---|
| `CONFIG_UPDATE` | 作为配置更新处理 |
| `CONFIG` | 拒绝。这类消息只能由排序节点生成 |
| `ORDERER_TRANSACTION` | 拒绝。v3.x 不再支持 |
| 其他 | 作为普通消息处理 |

通道不存在，或者本节点只是跟随者时，返回 `BAD_REQUEST`。

### 检查普通消息

`orderer/common/msgprocessor/standardchannel.go#StandardChannel.ProcessNormalMsg()` 先确认通道不在维护模式，再依次执行 `CreateStandardChannelFilters()` 创建的过滤器：

1. `EmptyRejectRule`：拒绝空消息。
2. `NewSizeFilter()`：拒绝大于 `BatchSize.AbsoluteMaxBytes` 的消息。
3. `NewExpirationRejectRule()`：拒绝证书已过期的签名者。`General.Authentication.NoExpirationChecks` 为 true 时，不创建该过滤器。
4. `NewSigFilter()`：检查签名者是否满足 `/Channel/Writers` 策略。

**排序节点不检查背书签名和读写集。** 即使背书不足，交易也会写入区块，再由 Peer 标记为无效。

检查通过后，`ProcessNormalMsg()` 返回检查时的配置序号（config sequence）。如果排队期间通道配置发生变化，共识模块会根据该序号重新检查消息。

### 计算新配置

配置更新由 `StandardChannel.ProcessConfigUpdateMsg()` 处理：

1. 执行上述过滤器。
2. `ProposeConfigUpdate()` 检查更新中的签名是否满足各配置项的修改策略，并计算新的完整配置，序号加 1；再检查新配置是否合法，包括节点是否支持所需的能力、共识节点的变更是否允许。
3. 排序节点把新配置封装成 `CONFIG` 消息并签名。
4. 对新消息再次执行过滤器，然后由 `orderer/common/msgprocessor/maintenancefilter.go#MaintenanceFilter.Apply()` 检查共识类型迁移的规则。

第 4 步再次检查，是因为新消息可能超过大小限制，或者本节点没有通道的写权限。

### 维护模式

从 Raft 迁移到 SmartBFT 时，通道要先进入维护模式。维护模式期间：

* 普通交易被拒绝，返回 `SERVICE_UNAVAILABLE`；
* 配置更新的签名者必须满足 `/Channel/Orderer/Writers` 策略。

`MaintenanceFilter` 只允许从 `etcdraft` 迁移到 `BFT`，不支持反向迁移。

### 提交共识

`ProcessMessage()` 先调用共识模块的 `WaitReady()`。对于 Raft，本节点是领导者时，如果正在处理配置区块，或未完成的区块数达到上限，该调用会阻塞；任何节点正在追赶区块时也会阻塞。客户端的提交速度由此受到限制。SmartBFT 的 `WaitReady()` 直接返回，由请求池的容量限制提交速度。

随后，普通消息调用 `Order()`，配置消息调用 `Configure()`，见 [排序后消息的处理](orderer_consume_msg.md)。

### 返回结果

**`SUCCESS` 只表示共识模块已接收消息，不代表交易已写入区块。** Raft 跟随者把消息发给领导者后就返回 `SUCCESS`，不等待处理结果；领导者故障或更换时，消息可能丢失。客户端应监听提交事件，超时未提交时重新提交。同一区块内，同一笔交易两次都通过前置检查时，Peer 会把后一次[标记为重复](peer_commit.md)（`DUPLICATE_TXID`）。

| 状态码 | 原因 |
|---|---|
| `SUCCESS` | 共识模块已接收消息 |
| `BAD_REQUEST` | 通道不存在、消息类型不受支持、消息过大、证书过期或配置更新无效 |
| `FORBIDDEN` | 签名者没有通道的写权限 |
| `SERVICE_UNAVAILABLE` | 通道处于维护模式、没有 Raft 领导者、共识模块已停止，SmartBFT 请求池已满或已有该请求，或者配置更新未通过 SmartBFT 的检查 |

返回 `SUCCESS` 以外的状态码后，排序节点会结束这个流，客户端需要重新建立连接。

### 与早期版本的差异

* **v2.5：** 有系统通道的节点收到不存在的通道的消息时，会转给系统通道处理：配置更新视为创建通道的请求，普通消息返回 `NOT_FOUND`。
* **v1.4：** 创建通道必须通过 `Broadcast` 提交给系统通道。

v1.4 的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/orderer_broadcast.md)。
