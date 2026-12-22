### setlevel.go

> 源码版本：Fabric 1.4 及更早版本

`peer logging setlevel <logger> <log level>` 命令的入口。

处理函数 `setLevel()` 调用 `AdminClient.SetModuleLogLevel()`，Peer 把 `<logger>=<log level>` 追加到当前的日志配置（logging spec）中。`<logger>` 是日志记录器名称，也作用于以它为前缀的下级记录器，如 `gossip` 作用于 `gossip.comm`。
