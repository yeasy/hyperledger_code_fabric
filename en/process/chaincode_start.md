## Chaincode Startup

> Source version: Fabric v3.1.5

Chaincode runs in its own process and communicates with the peer over a gRPC stream. **A peer can either start the chaincode or connect to a chaincode service that is already running.**

The two ways differ in which side opens the connection, shown by the blue arrows in the diagram.

![Two ways for a peer and chaincode to connect](_images/chaincode_start.svg)

### Chaincode Structure

A chaincode implements two methods, `Init()` and `Invoke()`, and calls the `Start` function of the shim package in `main()`:

```go
package main

import (
	"log"

	"github.com/hyperledger/fabric-chaincode-go/v2/shim"
	"github.com/hyperledger/fabric-protos-go-apiv2/peer"
)

type DemoChaincode struct{}

func (c *DemoChaincode) Init(stub shim.ChaincodeStubInterface) *peer.Response {
	return shim.Success(nil)
}

func (c *DemoChaincode) Invoke(stub shim.ChaincodeStubInterface) *peer.Response {
	value, err := stub.GetState("key")
	if err != nil {
		return shim.Error(err.Error())
	}
	return shim.Success(value)
}

func main() {
	if err := shim.Start(&DemoChaincode{}); err != nil {
		log.Fatal(err)
	}
}
```

The chaincode interface lives in a separate repository, `fabric-chaincode-go`. Most projects use `fabric-contract-api-go`, which adds transaction functions on top of this interface.

### When Chaincode Starts

Chaincode starts in these cases:

* **When the conditions are met, including after a peer restart.** Once the definition is committed, this organization has approved it and the package is installed, `core/chaincode/lifecycle/cache.go#Cache` puts the chaincode in a queue, and `core/chaincode/lifecycle/custodian.go#ChaincodeCustodian.Work()` starts it in the background.
* **When a transaction arrives.** If the chaincode is not running, `core/chaincode/chaincode_support.go#ChaincodeSupport.Launch()` starts it, and the transaction waits.

If several transactions arrive at once, the chaincode starts only once and all of them wait for the same result.

### Building the Chaincode

`core/chaincode/runtime_launcher.go#RuntimeLauncher.Launch()` builds the chaincode first and then chooses how to connect. A chaincode that has already been built is not built again.

`core/container/container.go#Router.Build()` tries two methods in order:

1. **External builders.** `core/container/externalbuilder/externalbuilder.go#Detector.Build()` runs the `detect` program of each builder in the configured order. The first builder that succeeds runs its `build` and `release` programs.
2. **Docker.** If no external builder matches, `core/container/dockercontroller/dockercontroller.go#DockerVM.Build()` builds a chaincode image.

### Connecting

#### The Peer Starts the Chaincode

By default, the peer starts a chaincode container and the chaincode connects to the peer:

1. `DockerVM.Start()` creates the container and passes the peer address and package ID through arguments and environment variables. With TLS enabled, it also copies in a client certificate issued for this chaincode.
2. The `shim.Start` function in the chaincode reads this configuration and connects to the chaincode service on the peer.

If an external builder built the chaincode and did not write `connection.json`, its `run` program starts the chaincode instead of Docker.

#### Chaincode as an External Service

Chaincode can also run separately as a service (Chaincode as a Service, CCaaS). In the `release` step, the external builder writes `connection.json`, which contains the address and TLS settings of the service. `core/chaincode/extcc/extcc_handler.go#ExternalChaincodeRuntime.Stream()` uses it to connect to the chaincode.

**With this method, the peer does not need access to Docker.** Operators start, upgrade and monitor the chaincode themselves, which suits environments such as Kubernetes. The `ccaas_builder` included with Fabric supports this method.

### Registering

Whichever side opens the connection, the remaining steps are the same. `core/chaincode/handler.go#Handler` handles them:

1. The chaincode sends `REGISTER` with its package ID.
2. `HandleRegister()` records the chaincode and replies with `REGISTERED`. A package ID cannot be registered twice.
3. The peer sends `READY`, which includes the settings for batched reads and writes.
4. The chaincode can now process transactions. See [Chaincode Execution](peer_callChaincode.md).

Startup, including the build, must finish within `chaincode.startuptimeout`, which is 300 seconds in the sample configuration. If the connection is lost, the peer deregisters the chaincode and starts it again when the next transaction arrives.

### System Chaincodes

`_lifecycle`, `cscc` and `qscc` are system chaincodes that run inside the peer process. `core/scc/scc.go#DeploySysCC()` replaces the gRPC stream with in-memory channels. Everything else works as it does for application chaincode.

### Differences from Earlier Versions

* **v2.5:** The startup process is the same, but `READY` carries no batch settings.
* **v1.4:** Except in development mode, application chaincode can only be started by the peer through Docker. External builders and external chaincode services are not supported.

For the full v1.4 analysis, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/chaincode_start.md).
