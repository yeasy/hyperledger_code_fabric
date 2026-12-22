### support.go

> Source version: Fabric 1.4 and earlier

Implements the peer support interface and its factory, providing methods for accessing peer resources.

```go
// Support gives access to peer resources and avoids calls to static methods
type Support interface {
	// GetApplicationConfig returns the configtxapplication.SharedConfig for the channel
	// and whether the Application config exists
	GetApplicationConfig(cid string) (channelconfig.Application, bool)

	// ChaincodeByName returns the definition (and whether they exist)
	// for a chaincode in a specific channel
	ChaincodeByName(chainname, ccname string) (resourcesconfig.ChaincodeDefinition, bool)
}
```

#### supportImpl

Implements the `Support` interface.

* GetApplicationConfig returns the configuration for the specified channel.

* ChaincodeByName returns the definition of the specified chaincode.



```go
// SupportFactory is a factory of Support interfaces
type SupportFactory interface {
	// NewSupport returns a Support interface
	NewSupport() Support
}
```

#### SupportFactoryImpl

Implements the `SupportFactory` factory to create `Support` instances.
