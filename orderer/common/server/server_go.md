#### server.go

> 源码版本：Fabric 1.4 及更早版本

实现 Orderer 对外提供的 gRPC 服务，包含 Broadcast 和 Deliver 两个接口。

```go
type server struct {
	bh    *broadcast.Handler
	dh    *deliver.Handler
	debug *localconfig.Debug
	*multichannel.Registrar
}
```

#### NewServer

新建一个 server 结构，其中 bh 和 dh 分别是 Broadcast 和 Deliver 请求的处理句柄，两者都通过 multichannel.Registrar 访问各通道的资源。

```go
func NewServer(
	r *multichannel.Registrar,
	metricsProvider metrics.Provider,
	debug *localconfig.Debug,
	timeWindow time.Duration,
	mutualTLS bool,
	expirationCheckDisabled bool,
) ab.AtomicBroadcastServer {
	s := &server{
		dh: deliver.NewHandler(
			deliverSupport{Registrar: r},
			timeWindow,
			mutualTLS,
			deliver.NewMetrics(metricsProvider),
			expirationCheckDisabled,
		),
		bh: &broadcast.Handler{
			SupportRegistrar: broadcastSupport{Registrar: r},
			Metrics:          broadcast.NewMetrics(metricsProvider),
		},
		debug:     debug,
		Registrar: r,
	}
	return s
}
```
