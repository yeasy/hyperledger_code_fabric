### ccproviderimpl.go

> Source version: Fabric 1.4 and earlier

The ccProviderImpl struct encapsulates higher-level methods for chaincode operations.

```go
type ccProviderImpl struct {
	txsim ledger.TxSimulator
}
```


It also supports chaincode execution.

#### ExecuteChaincode

* Creates a simple ChaincodeInvocationSpec containing only the chaincode name and Args.
* Calls Execute\(\) (see core/chaincode/exectransaction.go) to obtain the response and event. This is the main step.
* Returns response and event.
