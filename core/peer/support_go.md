### support.go

> 源码版本：Fabric 1.4 及更早版本

定义 Support 接口，供其他模块获取通道的应用配置。supportImpl 结构实现该接口。

```go
// Support gives access to peer resources and avoids calls to static methods
type Support interface {
	// GetApplicationConfig returns the configtxapplication.SharedConfig for the channel
	// and whether the Application config exists
	GetApplicationConfig(cid string) (channelconfig.Application, bool)
}
```

该文件还定义了工厂接口 SupportFactory，但 1.4.12 中没有它的实现。
