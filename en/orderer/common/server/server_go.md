#### server.go

> Source version: Fabric 1.4 and earlier

Implements the services the orderer provides through the broadcast and deliver interfaces.

### NewServer

Creates a Server struct with a broadcast handler and a deliver handler.

```go
type server struct {
	bh    broadcast.Handler
	dh    deliver.Handler
	debug *localconfig.Debug
	*multichannel.Registrar
}
```

NewServer initializes both handlers and attaches the multichannel.Registrar initialized earlier. The broadcast handler must also initialize a configuration update processor to handle CONFIG\_UPDATE transactions.

```go
func NewServer(r *multichannel.Registrar, _ crypto.LocalSigner, debug *localconfig.Debug, timeWindow time.Duration, mutualTLS bool) ab.AtomicBroadcastServer {
	s := &server{
		dh:        deliver.NewHandlerImpl(deliverSupport{Registrar: r}, timeWindow, mutualTLS),
		bh:        broadcast.NewHandlerImpl(broadcastSupport{Registrar: r}),
		debug:     debug,
		Registrar: r,
	}
	return s
}
```
