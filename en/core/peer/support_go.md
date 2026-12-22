### support.go

> Source version: Fabric 1.4 and earlier

Defines the Support interface, which other modules use to get the application configuration of a channel. The supportImpl structure implements it.

```go
// Support gives access to peer resources and avoids calls to static methods
type Support interface {
	// GetApplicationConfig returns the configtxapplication.SharedConfig for the channel
	// and whether the Application config exists
	GetApplicationConfig(cid string) (channelconfig.Application, bool)
}
```

The file also defines a factory interface, SupportFactory, but 1.4.12 has no implementation of it.
