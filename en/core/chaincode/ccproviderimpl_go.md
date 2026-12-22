### ccproviderimpl.go

> Source version: Fabric 1.4 and earlier

The CCProviderImpl structure implements the ccprovider.ChaincodeProvider interface, which other packages use to execute and stop chaincode. Each method simply calls the ChaincodeSupport method of the same name.

```go
type CCProviderImpl struct {
	cs *ChaincodeSupport
}
```

The main methods are:

* `Execute()` executes a chaincode and returns the response and the chaincode event.
* `ExecuteLegacyInit()` runs the chaincode's `Init()` method during instantiation or upgrade. At that point, lscc has no committed data for the chaincode, so the caller passes in the chaincode information directly.
* `Stop()` stops a chaincode.
