## factory

> Source version: Fabric 1.4 and earlier

This package supports the factory pattern and provides several BCCSP factory implementations.

The common factory interface is:

```go
type BCCSPFactory interface {

	// Name returns the name of this factory
	Name() string

	// Get returns an instance of BCCSP using opts.
	Get(opts *FactoryOpts) (bccsp.BCCSP, error)
}
```

The package implements three factory structures:

* SWFactory creates software BCCSP instances.
* PKCS11Factory creates BCCSP instances backed by a hardware security module. It is available only in binaries built with the `pkcs11` build tag.
* PluginFactory loads a BCCSP implementation from a Go plugin.
