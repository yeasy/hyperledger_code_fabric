### ordererenv.go

> 源码版本：Fabric 1.4 及更早版本

处理命令行中与 orderer 相关的选项。

#### SetOrdererEnv

把命令行中传入的 orderer 选项写入 viper 的 `orderer.*` 配置项，供 `configFromEnv()` 读取。

#### AddOrdererFlags

为命令添加 orderer 相关选项，如 `-o`、`--tls`、`--cafile`。
