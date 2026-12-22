### chaincode\_support.go

> Source version: Fabric 1.4 and earlier

This file primarily implements ChaincodeSupport, the main peer-side data structure for chaincode support. The peer initializes an instance of this struct at startup.

```go
type ChaincodeSupport struct {
	ca                accesscontrol.CA
	auth              accesscontrol.Authenticator
	runningChaincodes *runningChaincodes
	peerAddress       string
	ccStartupTimeout  time.Duration
	peerNetworkID     string
	peerID            string
	keepalive         time.Duration
	chaincodeLogLevel string
	shimLogLevel      string
	logFormat         string
	executetimeout    time.Duration
	userRunsCC        bool
	peerTLS           bool
}
```

The runningChaincodes struct plays a central role. It uses chaincodeMap to track handlers for all associated chaincode containers. Each container has a corresponding handler in the map once it starts.

```go
// runningChaincodes contains maps of chaincodeIDs to their chaincodeRTEs
type runningChaincodes struct {
    sync.RWMutex
    // chaincode environment for each chaincode
    chaincodeMap map[string]*chaincodeRTEnv

    //mark the starting of launch of a chaincode so multiple requests
    //do not attempt to start the chaincode at the same time
    launchStarted map[string]bool
}

type chaincodeRTEnv struct {
    handler *Handler
}
```

The main methods are:

* `Execute(ctxt context.Context, cccid *ccprovider.CCContext, msg *pb.ChaincodeMessage, timeout time.Duration) (*pb.ChaincodeMessage, error)` executes a transaction on the chaincode side.
* `HandleChaincodeStream(ctxt context.Context, stream ccintf.ChaincodeStream) error` handles the message stream from a chaincode container.
* `Launch(context context.Context, cccid *ccprovider.CCContext, spec interface{}) (*pb.ChaincodeID, *pb.ChaincodeInput, error)` starts a chaincode container and waits for it to register.
* `Register(stream pb.ChaincodeSupport_RegisterServer) error` creates and initializes the peer-side Handler for the chaincode.
* `Stop(context context.Context, cccid *ccprovider.CCContext, cds *pb.ChaincodeDeploymentSpec) error` stops a chaincode container.
