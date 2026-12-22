### configtx\_processor.go

> 源码版本：Fabric 1.4 及更早版本

实现 core/ledger/customtx 包中的 Processor 接口，在提交区块时处理配置交易。

#### GenerateSimulationResults

实现 Processor 接口的方法。从信封（Envelope）中取出交易类型，只处理 CONFIG 类型，调用 `processChannelConfigTx()`。其他类型返回错误。

#### processChannelConfigTx

从交易中取出完整的通道配置，序列化后写入交易模拟器，随区块提交保存到状态数据库。命名空间为空字符串，键为 `resourcesconfigtx.CHANNEL_CONFIG_KEY`。
