### broadcastclient.go

> 源码版本：Fabric 1.4 及更早版本

定义并实现 `peer` 命令向 orderer 发送交易所用的 BroadcastClient 接口。

```go
type BroadcastClient interface {
	//Send data to orderer
	Send(env *cb.Envelope) error
	Close() error
}

type broadcastClient struct {
	client ab.AtomicBroadcast_BroadcastClient
}
```

#### GetBroadcastClient

创建一个 BroadcastClient 实例，用于和 orderer 交互。

* `NewOrdererClientFromEnv()` 根据 orderer 相关配置创建 OrdererClient；
* 调用 OrdererClient 的 `Broadcast()` 建立 gRPC 流。

#### getAck

从流中读取应答。状态不是 SUCCESS 时返回错误。

#### Send

向流中发送信封，再调用 `getAck()` 等待应答。

#### Close

调用 `CloseSend()` 关闭流的发送端。
