#### expiration.go

> 源码版本：Fabric 1.4 及更早版本

判断消息是否过期的过滤器。

```go
type expirationRejectRule struct {
    filterSupport resources
}
```

#### Apply

从消息envelope中取出identity，判断identity标识是否过期。
