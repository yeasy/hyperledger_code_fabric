### commonutils.go

> 源码版本：Fabric 1.4 及更早版本

主要的函数包括：

| 函数 | 作用 | 返回值 |
| --- | --- | --- |
| `UnmarshalPayload([]byte)` | 将字节数据解码为 Payload | `*cb.Payload, error` |
| `UnmarshalEnvelope([]byte)` | 将字节数据解码为 Envelope | `*cb.Envelope, error` |
| `ExtractEnvelope(*cb.Block, int)` | 从区块中提取指定序号的 Envelope | `*cb.Envelope, error` |
| `ExtractPayload(*cb.Envelope)` | 从 Envelope 中提取 Payload | `*cb.Payload, error` |
| `UnmarshalChannelHeader([]byte)` | 将字节数据解码为 ChannelHeader | `*cb.ChannelHeader, error` |
| `UnmarshalChaincodeID([]byte)` | 将字节数据解码为 ChaincodeID | `*pb.ChaincodeID, error` |
| `SignOrPanic(crypto.LocalSigner, []byte)` | 对消息签名，出错时 panic | `[]byte` |
| `IsConfigBlock(*cb.Block)` | 判断是否为配置区块 | `bool` |

IsConfigBlock 解析区块中第一个 Envelope 的 ChannelHeader，类型为 CONFIG 或 ORDERER_TRANSACTION 时返回 true。

其他函数用于创建 ChannelHeader、SignatureHeader 等结构。
