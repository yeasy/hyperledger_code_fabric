### deliverevents.go

> 源码版本：Fabric 1.4 及更早版本

实现 Peer 的 deliver 服务，向客户端发送区块。

```go
type server struct {
	dh                    *deliver.Handler
	policyCheckerProvider PolicyCheckerProvider
}
```

请求中指定起止区块。server 使用 deliver.Handler 从账本依次读取区块并发送给客户端，如果请求的区块还没有生成，默认会等待。

#### NewDeliverEventsServer

创建 deliver 服务，在 `peer node start` 启动节点时调用。

#### Deliver

发送完整的区块。请求者默认需要满足通道的 Readers 策略。

#### DeliverFiltered

发送过滤后的区块，只包含交易 ID、交易类型、验证结果，以及去掉内容的链码事件，用于确认交易是否已提交。请求者默认也需要满足通道的 Readers 策略。
