### getlevel.go

> 源码版本：Fabric 1.4 及更早版本

`peer logging getlevel <logger>` 命令的入口。

处理函数 `getLevel()` 先校验参数并初始化命令工厂，再调用 `AdminClient.GetModuleLogLevel()` 向 Peer 查询指定日志记录器（logger）的级别，最后输出结果。
