## 链码执行过程

> 源码版本：Fabric v3.1.5

背书节点在模拟执行阶段调用链码。**链码本身不保存状态**，读写请求都发回 Peer，由 Peer 通过交易模拟器处理。

本章从 `core/endorser/endorser.go#Endorser.callChaincode()` 开始分析。此前的检查见 [Peer 提案背书过程](peer_endorse.md)，链码的启动见 [链码启动过程](chaincode_start.md)。

### 发送交易

调用依次经过以下函数：

1. `core/endorser/support.go#SupportImpl.Execute()` 用装饰器处理链码输入。
2. `core/chaincode/chaincode_support.go#ChaincodeSupport.Invoke()` 用 `CheckInvocation()` 确定链码包，再用 `Launch()` 确保链码已经启动。
3. `core/chaincode/handler.go#Handler.Execute()` 建立交易上下文，把消息发给链码，等待结果。

交易上下文（`TransactionContext`）保存交易模拟器、历史查询器和提案，用通道 ID 和交易 ID 标识。因此，同一个链码连接可以同时处理多笔交易。

消息类型通常为 `TRANSACTION`，对应链码的 `Invoke()` 方法。链码定义要求初始化时，每个新版本的第一次调用必须设置 `IsInit`（命令行参数为 `--isInit`），消息类型为 `INIT`，对应 `Init()` 方法。

### 处理链码请求

除批量接口外，链码每次读写状态，都会向 Peer 发送一条消息，并等待响应。`Handler` 收到消息后，由 `HandleTransaction()` 找到交易上下文，再调用对应的函数：

| 操作 | 消息类型 | 处理函数 |
|---|---|---|
| 读取一个键 | `GET_STATE` | `HandleGetState()` |
| 批量读取 | `GET_STATE_MULTIPLE` | `HandleGetStateMultipleKeys()` |
| 范围查询 | `GET_STATE_BY_RANGE` | `HandleGetStateByRange()` |
| 富查询 | `GET_QUERY_RESULT` | `HandleGetQueryResult()` |
| 历史查询 | `GET_HISTORY_FOR_KEY` | `HandleGetHistoryForKey()` |
| 写入 | `PUT_STATE` | `HandlePutState()` |
| 删除 | `DEL_STATE` | `HandleDelState()` |
| 批量写入 | `WRITE_BATCH_STATE` | `HandleWriteBatch()` |
| 清除私有数据 | `PURGE_PRIVATE_DATA` | `HandlePurgePrivateData()` |
| 调用其他链码 | `INVOKE_CHAINCODE` | `HandleInvokeChaincode()` |

使用时应注意：

* **同一笔交易中，读取不到尚未提交的写入。** `GetState()` 返回的始终是已提交的值。
* 每笔交易同一时间只能有一个未完成的请求，不能在多个协程中并发读写状态。
* 每次读写都有一次网络往返。需要访问大量键时，应使用批量接口：链码调用 `StartWriteBatch()` 后，写入会先在本地累积，再一起发送；`GetMultipleStates()` 一次读取多个键。Peer 没有启用 `chaincode.runtimeParams` 中的相应开关时，仍会逐个发送。
* 查询结果分批返回，每批最多 100 条，总数受 `ledger.state.totalQueryLimit` 限制。

### 调用其他链码

`HandleInvokeChaincode()` 检查调用者的权限后，在本节点上执行目标链码。结果取决于两个链码是否在同一通道：

| | 同一通道 | 不同通道 |
|---|---|---|
| 交易模拟器 | 与调用方共用 | 为目标通道新建 |
| 写入 | 计入当前交易 | **丢弃** |
| 读取 | 提交时检查版本 | 提交时不检查 |

在同一通道内，如果被调用的链码写入了数据，交易还必须满足该链码的背书策略。无论是否跨通道，背书节点都必须安装被调用的链码；跨通道调用时，还必须已加入目标通道。

跨通道调用只适合查询。

### 返回结果

链码执行完成后返回 `COMPLETED`，其中包含响应和链码事件。`Handler.Execute()` 收到后返回，并删除交易上下文。

以下情况返回错误，节点不会背书：

* 执行时间超过 `chaincode.executetimeout`，示例值为 30 秒；
* 链码连接中断；
* `Init()` 返回错误。

`Invoke()` 返回的错误状态码不会成为执行错误，而是写入提案响应，由背书过程处理。

超时只会使 Peer 停止等待，**不会终止链码中正在执行的函数**。链码应避免长时间运算和无限循环。

### 与早期版本的差异

* **v2.5：** 没有批量读写，这两项功能从 v3.1 开始提供。链码批量写入需使用 `fabric-chaincode-go` v2.1.0 或更高版本，批量读取需使用 v2.2.0 或更高版本。
* **v1.4：** 不支持清除私有数据。

v1.4 的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/peer_callChaincode.md)。
