## 调用链码

> 源码版本：Fabric v3.1.5

调用链码会产生一笔交易，依次经过背书、排序和提交。应用程序通过 Gateway 服务完成这些步骤，`peer chaincode invoke` 命令则由客户端自行完成。

**交易提交到排序服务，不代表调用成功。** 客户端必须等待交易提交，并检查验证码。

### 通过 Gateway 调用

Gateway 是 Peer 上的 gRPC 服务，由 `peer.gateway.enabled` 控制，默认启用，同时要求启用服务发现（`peer.discovery.enabled`）。应用程序使用 `fabric-gateway` 客户端库，只需要连接一个可信的 Peer。

下图是一笔交易从背书到提交的过程。`Submit()` 返回时，交易还没有写入账本。

![Gateway 完成背书、提交和状态查询](_images/gateway_invoke.svg)

#### 背书

客户端签署提案后，调用 `internal/pkg/gateway/endorse.go#Server.Endorse()`。客户端没有指定背书组织时，由 Gateway 选择：

1. `planFromFirstEndorser()` 先在本组织的一个节点上执行提案。本组织没有安装该链码的可用节点时，改用其他组织的节点。
2. 根据响应中的 `Interest` 字段，得知交易涉及哪些链码、私有数据集合和键级背书策略。
3. 通过服务发现得到满足策略的节点组合，向其余节点请求背书。某个节点失败时，改用同一组中的其他节点，或换用其他组合。

各节点的执行结果必须一致。Gateway 收集到足够的背书后，组装交易并返回给客户端。

提案含有临时数据（transient data）时，Gateway 只选择有权接收这些数据的组织，以免泄露。本组织没有安装该链码的可用节点，或仅由有权接收的组织背书不能满足背书策略时，返回错误，由客户端指定组织。

#### 提交

客户端对交易签名，再调用 `internal/pkg/gateway/submit.go#Server.Submit()`。发送方式取决于共识类型：

* **Raft：** `submitNonBFT()` 按随机顺序尝试各排序节点，有一个接受即成功；
* **SmartBFT：** `submitBFT()` 发给所有排序节点，接受的节点达到法定数量才算成功。

#### 等待提交

客户端调用 `internal/pkg/gateway/commitstatus.go#Server.CommitStatus()`，等待交易所在的区块提交。返回结果包含验证码和区块编号。

`VALID` 表示交易通过验证。Peer 按写集更新世界状态。写集为空时，交易记入账本，世界状态不变。

其他情况需要根据[验证码](peer_commit.md#常见验证码)处理。例如，发生 `MVCC_READ_CONFLICT` 时，可以重新执行整个过程，得到一笔新的交易。

### 使用命令行调用

[Go 示例链码](cc_install.md)的 `CreateAsset` 依次接收资产编号、颜色、尺寸、所有人和估值。资产编号必须尚未使用。

```bash
peer chaincode invoke -C mychannel -n basic -c '{"Args":["CreateAsset","asset7","blue","5","Alice","300"]}' -o orderer.example.com:7050 --peerAddresses peer0.org1.example.com:7051 --peerAddresses peer0.org2.example.com:9051 --waitForEvent
```

`internal/peer/chaincode/common.go#ChaincodeInvokeOrQuery()` 完成以下步骤：

1. 生成提案并签名。
2. `processProposals()` 同时向 `--peerAddresses` 指定的所有 Peer 请求背书。
3. 确认各背书结果一致，组装交易并签名。
4. 把交易发给排序节点。
5. 指定 `--waitForEvent` 时，通过事件服务等待所有指定的 Peer 提交该交易，并检查验证码。

命令行工具不会自动选择背书节点，用户需要指定足够多的组织。**没有指定 `--waitForEvent` 时，命令显示成功只代表排序节点已接受交易。**

### 与早期版本的差异

* **v2.5：** 过程基本相同，但没有 SmartBFT 的提交方式。Gateway 从 v2.4 开始提供。
* **v1.4：** 没有 Gateway 服务，由客户端 SDK 选择背书节点、收集背书和提交交易。

v1.4 的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/cc_invoke.md)。
