### chaincode\_support.go

> Source version: Fabric 1.4 and earlier

This file mainly implements ChaincodeSupport, the main data structure for managing chaincode on the peer side. The peer creates it at startup.

```go
type ChaincodeSupport struct {
	Keepalive        time.Duration
	ExecuteTimeout   time.Duration
	UserRunsCC       bool
	Runtime          Runtime
	ACLProvider      ACLProvider
	HandlerRegistry  *HandlerRegistry
	Launcher         Launcher
	SystemCCProvider sysccprovider.SystemChaincodeProvider
	Lifecycle        Lifecycle
	appConfig        ApplicationConfigRetriever
	HandlerMetrics   *HandlerMetrics
	LaunchMetrics    *LaunchMetrics
}
```

The handlers map in HandlerRegistry holds the Handler of each registered chaincode. Its key is "chaincode name:version". The launching map records the chaincodes that have been launched, so that several requests do not start the same chaincode at the same time.

```go
type HandlerRegistry struct {
	allowUnsolicitedRegistration bool // from cs.userRunsCC

	mutex     sync.Mutex              // lock covering handlers and launching
	handlers  map[string]*Handler     // chaincode cname to associated handler
	launching map[string]*LaunchState // launching chaincodes to LaunchState
}
```

Only in development mode (UserRunsCC is true) does the peer accept a registration from a chaincode that it did not start itself.

The main methods are:

* `Execute(txParams *ccprovider.TransactionParams, cccid *ccprovider.CCContext, input *pb.ChaincodeInput) (*pb.Response, *pb.ChaincodeEvent, error)` executes a chaincode and returns the response and the chaincode event. It starts the chaincode first if it is not running. It returns an error if execution takes longer than `chaincode.executetimeout`, which is 30 seconds in the sample configuration.
* `ExecuteLegacyInit()` starts the chaincode and runs its `Init()` method during instantiation or upgrade.
* `Launch(chainID, chaincodeName, chaincodeVersion string, qe ledger.QueryExecutor) (*Handler, error)` returns the Handler of a chaincode. If the chaincode is not running, it starts the chaincode and waits for it to register, for up to `chaincode.startuptimeout`, which is 300 seconds in the sample configuration.
* `Register(stream pb.ChaincodeSupport_RegisterServer) error` is the gRPC service method through which a chaincode connects to the peer. It calls `HandleChaincodeStream()`.
* `HandleChaincodeStream(stream ccintf.ChaincodeStream) error` creates a Handler for the message stream of a chaincode and processes messages in a loop until the connection ends.
* `Stop(ccci *ccprovider.ChaincodeContainerInfo) error` stops a chaincode.
