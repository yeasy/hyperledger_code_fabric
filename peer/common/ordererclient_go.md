### ordererclient.go

> 源码版本：Fabric 1.4 及更早版本

OrdererClient 封装与 orderer 的通信。

#### NewOrdererClientFromEnv

根据配置创建 OrdererClient。

* 调用 `configFromEnv()` 读取 orderer 相关配置；
* 调用 `NewGRPCClient()` 创建 GRPCClient；
* 用 GRPCClient 和地址等配置构造 OrdererClient。

#### Broadcast

连接 orderer 地址，打开 AtomicBroadcast 服务的 Broadcast 流，返回 AtomicBroadcast\_BroadcastClient。

#### Deliver

连接 orderer 地址，打开 AtomicBroadcast 服务的 Deliver 流，返回 AtomicBroadcast\_DeliverClient。

#### Certificate

返回客户端 TLS 证书。没有配置时返回空证书。
