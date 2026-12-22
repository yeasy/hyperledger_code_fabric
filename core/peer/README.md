## peer

> 源码版本：Fabric 1.4 及更早版本

Peer 节点的核心实现，主要包括：

* 通道管理（peer.go）：创建和恢复通道，保存各通道的账本、配置等资源。
* 配置读取（config.go）：读取和缓存 Peer 地址、gRPC 服务和 TLS 证书等配置。
* 配置交易处理（configtx\_processor.go、configtx\_util.go）：将通道配置保存到状态数据库。
* deliver 服务（deliverevents.go）：向客户端发送区块。
