## Orderer 节点 Deliver 请求的处理

> 源码版本：Fabric v3.1.5

Peer 和客户端通过 `Deliver` 接口拉取区块。请求中的 `SeekInfo` 指定起止位置，排序节点按顺序返回区块。终点可以设为尚未产生的区块，这样**一次请求就能持续接收新区块**。

`orderer/common/server/server.go` 中的 `server.Deliver()` 设置权限检查方式，再把流交给 `common/deliver/deliver.go#Handler.Handle()`。后者逐个读取请求，由 `Handler.deliverBlocks()` 处理，如下图所示。Peer 的事件服务也使用这套代码。图中左侧的步骤对每个请求执行一次，右侧的步骤对每个区块执行一次。

![一个 Deliver 请求的处理过程](_images/orderer_common_deliver.svg)

### 检查请求

`parseEnvelope()` 解析请求，`validateChannelHeader()` 检查通道头：

* 时间戳与节点时间的偏差不超过 `General.Authentication.TimeWindow`，示例值为 15 分钟；
* 启用双向 TLS 时，通道头中的证书哈希与客户端的 TLS 证书一致，防止他人截取请求后重放。

随后，节点查找通道并解析 `SeekInfo`。共识模块异常时拒绝请求，例如 3 个及以上节点的 Raft 集群没有领导者；`ErrorResponse` 设为 `BEST_EFFORT` 的请求不受此限制，可以继续读取已有的区块。

### 检查权限

`NewSessionAC()` 为请求创建访问控制对象，`Evaluate()` 检查签名者是否满足 `/Channel/Readers` 策略。通道处于维护模式时，改为检查 `/Channel/Orderer/Readers` 策略，此时普通 Peer 不能拉取区块。

**发送每个区块之前，都会再次调用 `Evaluate()`。** 签名者的证书到期，或者通道配置更新后策略不再允许访问时，节点立即停止发送。

### 发送区块

节点根据 `SeekInfo` 中的起点创建账本迭代器，并确定终点。`SeekInfo` 的主要字段如下。

| 字段 | 可选值 | 作用 |
|---|---|---|
| `Start`、`Stop` | `Oldest`、`Newest`、`Specified` | 区块范围，两者都必须指定。`Start` 还可以设为 `NextCommit`，从下一个区块开始 |
| `Behavior` | `BLOCK_UNTIL_READY`、`FAIL_IF_NOT_READY` | 区块不存在时，等待或返回 `NOT_FOUND`。起始位置超过下一个区块时，始终返回 `NOT_FOUND` |
| `ErrorResponse` | `STRICT`、`BEST_EFFORT` | 共识模块异常时，中止或继续发送 |
| `ContentType` | `BLOCK`、`HEADER_WITH_SIG` | 发送完整区块，或只发送区块头和元数据 |

此后逐个读取并发送区块，直到终点。

`HEADER_WITH_SIG` 用于 SmartBFT 通道。Peer 从一个排序节点接收完整区块，同时从其他节点接收区块头和签名，由此发现前者是否扣留了区块。配置区块总是完整发送，因为接收方需要用它更新验证规则。

### 返回结果

请求的区块全部发送后，节点返回 `SUCCESS`，继续等待流中的下一个请求。返回其他状态码后，流随即结束。

| 状态码 | 原因 |
|---|---|
| `SUCCESS` | 已发送全部区块 |
| `BAD_REQUEST` | 请求格式错误、时间戳超出范围、证书哈希不符，或起止位置无效 |
| `FORBIDDEN` | 签名者没有读权限，或者权限在发送期间失效 |
| `NOT_FOUND` | 通道不存在、本节点只是跟随者，或者区块尚未产生 |
| `SERVICE_UNAVAILABLE` | 共识模块异常，或读取账本失败 |

### 与早期版本的差异

* **v2.5：** 没有 `HEADER_WITH_SIG`，只能发送完整区块。
* **v1.4：** 处理流程基本相同，同样只能发送完整区块。

v1.4 的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/orderer_deliver.md)。
