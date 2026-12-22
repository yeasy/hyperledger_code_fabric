### revertlevels.go

> 源码版本：Fabric 1.4 及更早版本

`peer logging revertlevels` 命令的入口。

处理函数 `revertLevels()` 调用 `AdminClient.RevertLogLevels()`，请求 Peer 把日志级别恢复为启动时的配置。
