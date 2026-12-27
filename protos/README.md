# protos

> 源码版本：Fabric v3.1.5

Fabric 用 Protocol Buffers 定义消息和 gRPC 服务。**对外使用的定义已从主仓库拆出。**

| 位置 | 内容 |
|---|---|
| [fabric-protos](https://github.com/hyperledger/fabric-protos) | proto 源文件 |
| [fabric-protos-go-apiv2](https://github.com/hyperledger/fabric-protos-go-apiv2) | 生成的 Go 代码，v3.x 使用 |
| [fabric-protos-go](https://github.com/hyperledger/fabric-protos-go) | 生成的 Go 代码，使用旧版 API，v2.5 使用 |
| 主仓库的 `protoutil` 包 | 构造和解析消息的辅助函数，原 `protos/utils` |

只在内部使用的消息仍保存在主仓库中，例如 `common/ledger/blkstorage/storage.proto`，由 `make protos` 生成代码。

### 主要消息

| 包 | 消息 | 用途 |
|---|---|---|
| `common` | `Envelope`、`Block` | 带签名的消息、区块 |
| `common` | `ConfigUpdate` | 通道配置更新 |
| `peer` | `SignedProposal`、`ProposalResponse` | 交易提案和背书结果 |
| `peer` | `Transaction` | 背书后的交易 |
| `peer` | `ChaincodeMessage` | Peer 与链码之间的消息 |
| `ledger/rwset` | `TxReadWriteSet` | 读写集 |
| `orderer` | `BroadcastResponse`、`DeliverResponse` | 排序服务的响应 |

一笔交易逐层嵌套：`Envelope` 包含签名和 `Payload`；`Payload` 包含通道头、签名头和 `Transaction`；`Transaction` 包含链码提案、执行结果和各组织的背书。各层以字节形式保存，需要逐层解析。

### protoutil

常用函数包括：

* `protoutil/proputils.go#CreateChaincodeProposal()`：生成交易提案；
* `protoutil/txutils.go#CreateSignedTx()`：检查各背书结果是否一致，组装并签名交易；
* `protoutil/proputils.go#ComputeTxID()`：根据随机数和创建者计算交易 ID；
* `protoutil/blockutils.go#BlockHeaderHash()`：把区块头按 ASN.1 编码，再计算哈希。

Protocol Buffers 不保证同一消息的编码结果始终相同。因此，签名和哈希都针对已经编码的字节，不能重新编码后再计算。

1.4 及更早版本的说明见 [附录](../legacy/README.md)。
