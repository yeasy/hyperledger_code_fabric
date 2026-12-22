### configtx\_util.go

> 源码版本：Fabric 1.4 及更早版本

配置交易的一些通用函数。

#### computeFullConfig

用当前通道配置验证配置更新交易，返回应用更新后的完整配置。

#### retrievePersistedChannelConfig

从状态数据库读取已保存的通道配置。

#### serialize 和 deserialize

序列化和反序列化通道配置（common.Config）。
