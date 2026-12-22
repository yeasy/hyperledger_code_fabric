### config.go

> 源码版本：Fabric 1.4 及更早版本

定义 gRPC 服务端和客户端的配置结构（ServerConfig、ClientConfig、SecureOptions、KeepaliveOptions）及默认值，例如消息大小上限 100 MB、连接超时 5 秒。

`ServerKeepaliveOptions()` 和 `ClientKeepaliveOptions()` 把心跳参数转换为 gRPC 选项。
