#### expiration.go

> 源码版本：Fabric 1.4 及更早版本

检查消息签名者的身份（证书）是否过期的过滤器。

```go
type expirationRejectRule struct {
    filterSupport resources
}
```

#### Apply

从消息 Envelope 中取出签名者的身份，如果证书已过期则返回错误。仅当通道的 Orderer 能力支持 ExpirationCheck 时才执行检查。
