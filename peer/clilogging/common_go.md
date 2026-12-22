### common.go

> 源码版本：Fabric 1.4 及更早版本

clilogging 的通用函数。

#### InitCmdFactory

初始化命令工厂 LoggingCmdFactory。它包含与 Peer 通信的 AdminClient，以及把请求封装为签名信封（Envelope）的函数。

#### checkLoggingCmdParams

校验命令参数。revertlevels 和 getlogspec 不接受参数，其他子命令至少需要一个参数，setlevel 还要求提供有效的日志级别。
