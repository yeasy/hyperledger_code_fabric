## 查询链码

> 源码版本：Fabric v3.1.5

查询只执行提案，然后读取响应，**不会把交易提交到排序服务**，因此不会改变账本。如果链码执行了写操作，这些模拟写入会被丢弃。

### 通过 Gateway 查询

客户端签署提案后，调用 `internal/pkg/gateway/evaluate.go#Server.Evaluate()`：

1. 列出安装了该链码的 Peer：本组织的节点在前，其他组织的节点在后，各自按账本高度从高到低排列。提案含有临时数据时，默认只使用本组织的节点。
2. 依次发送提案。节点不可用或自身出错时，尝试下一个；链码返回的错误直接交给客户端。
3. 返回链码的执行结果。

### 使用命令行查询

```bash
peer chaincode query -C mychannel -n basic -c '{"Args":["ReadAsset","asset7"]}'
```

`internal/peer/chaincode/query.go` 与调用命令使用同一个函数 `ChaincodeInvokeOrQuery()`，参数 `invoke` 为 false 时，不组装和提交交易。该命令只能连接一个 Peer。

### 结果的可靠性

查询结果来自单个 Peer，使用时应注意：

* **结果可能不是最新的。** 节点可能还没有提交最新的区块；
* **结果没有经过其他组织确认。** 应连接可信的 Peer，通常是本组织的节点；
* 需要在账本中留下查询记录时，应按[调用链码](cc_invoke.md)的方式提交交易。

查询账本中的区块和交易，可以使用系统链码 `qscc`。它的 `GetChainInfo`、`GetBlockByNumber` 和 `GetTransactionByID` 等函数由 `core/scc/qscc/query.go#LedgerQuerier.Invoke()` 处理。

### 与早期版本的差异

* **v2.5：** 过程相同。
* **v1.4：** 没有 Gateway 服务，由客户端直接向 Peer 发送提案。

v1.4 的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/cc_query.md)。
