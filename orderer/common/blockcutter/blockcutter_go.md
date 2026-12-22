#### blockcutter.go

> 源码版本：Fabric 1.4 及更早版本

按照消息的大小和数量切割区块，对外提供 Receiver 接口。

```go
type Receiver interface {
    Ordered(msg *cb.Envelope) (messageBatches [][]*cb.Envelope, pending bool)

    Cut() []*cb.Envelope
}
```

#### NewReceiverImpl

新建一个 Receiver 实例，即区块切割器。

#### Ordered

按排序后的顺序逐条传入消息，根据通道配置中的 BatchSize 判断是否切割：

* 如果消息大小超过 PreferredMaxBytes，则先切出待处理的消息（如果有），再将该消息单独作为一批。
* 否则，如果加入该消息后，待处理消息的总大小会超过 PreferredMaxBytes，则先切出待处理的消息，再加入该消息。
* 加入后，如果待处理消息的数量达到 MaxMessageCount，则切出一批。

返回切出的消息批次（最多两批），以及是否仍有待处理的消息。

#### Cut

返回当前待处理的一批消息，并开始新的一批。出块超时（BatchTimeout）时，由共识模块调用。
