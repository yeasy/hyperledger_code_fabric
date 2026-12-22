#### main.go

> Source version: Fabric 1.4 and earlier

When the orderer starts, its main function calls the `Main()` function defined here.

The core code is straightforward.

```go
// Main is the entry point of orderer process
func Main() {
    fullCmd := kingpin.MustParse(app.Parse(os.Args[1:]))

    // "version" command
    if fullCmd == version.FullCommand() {
        fmt.Println(metadata.GetVersionInfo())
        return
    }

    conf := config.Load()
    initializeLoggingLevel(conf)
    initializeLocalMsp(conf)

    Start(fullCmd, conf)
}
```

The following figure shows the overall call sequence.

![Main\(\) function in the orderer.common.server package](../../_images/orderer_common_server_Start.png)

The functions perform the following tasks.

* config.Load\(\) reads settings from the local configuration file and environment variables and builds a configuration tree.
* initializeLoggingLevel\(conf\) sets the logging level.
* initializeLocalMsp\(conf\) configures the MSP.
* Start\(\) performs the main startup tasks.

##### initializeLocalMsp

Reads the local MSP data from the path specified in orderer.yaml.

```golang
func initializeLocalMsp(conf *config.TopLevel) {
    // Load local MSP
    err := mspmgmt.LoadLocalMsp(conf.General.LocalMSPDir, conf.General.BCCSP, conf.General.LocalMSPID)
    if err != nil { // Handle errors reading the config file
        logger.Fatal("Failed to initialize local MSP:", err)
    }
}
```

##### Start\(\)

Start\(\) performs the main steps in starting an orderer node.

First, it uses localmsp to create a signer.

Next, it initializes the ledgers. If no ledger files exist locally, it must initialize the system channel. It determines whether to read the genesis block from an external file or construct it from the supplied configuration.

It then creates a gRPC server with two service interfaces, Broadcast\(\) and Deliver\(\).

Finally, it starts the gRPC service.

```golang
func Start(cmd string, conf *config.TopLevel) {
    signer := localmsp.NewSigner()
    manager := initializeMultichannelRegistrar(conf, signer)
    server := NewServer(manager, signer, &conf.Debug)

    switch cmd {
    case start.FullCommand(): // "start" command
        logger.Infof("Starting %s", metadata.GetVersionInfo())
        initializeProfilingService(conf)
        grpcServer := initializeGrpcServer(conf)
        ab.RegisterAtomicBroadcastServer(grpcServer.Server(), server)
        logger.Info("Beginning to serve requests")
        grpcServer.Start()
    case benchmark.FullCommand(): // "benchmark" command
        logger.Info("Starting orderer in benchmark mode")
        benchmarkServer := performance.GetBenchmarkServer()
        benchmarkServer.RegisterService(server)
        benchmarkServer.Start()
    }
}
```

##### initializeGrpcServer

Creates the gRPC server.

```golang
grpcServer, err := comm.NewGRPCServerFromListener(lis, secureConfig)
if err != nil {
logger.Fatal("Failed to return new GRPC server:", err)
}
```

### initializeMultichannelRegistrar

This is a key initialization step.

It initializes a multichannel.Registrar struct, the central point of access and control for the entire service.

```go
type Registrar struct {
	chains          map[string]*ChainSupport
	consenters      map[string]consensus.Consenter
	ledgerFactory   blockledger.Factory
	signer          crypto.LocalSigner
	systemChannelID string
	systemChannel   *ChainSupport
	templator       msgprocessor.ChannelConfigTemplator
	callbacks       []func(bundle *channelconfig.Bundle)
}
```

The createLedgerFactory\(\) function initializes the ledger. Supported types include file, json, and ram. For a file ledger, it creates the ledger in the specified local directory (/var/production/chains). The chain associated with the ledger automatically receives the name chain\_FILENAME. The blockchain is then initialized with either a supplied or an automatically generated genesis block. This completes ledger initialization.

Next, it initializes two types of consenters, solo and kafka.

The multichannel.NewRegistrar\(\) function uses the ledger, consenters, and supplied signer to construct a multichannel.Registrar that handles messages.

The multichannel.NewRegistrar\(\) function checks for existing local chain files, such as those present after a restart, and performs the following steps for each chain.

* Creates a ledger factory.
* Retrieves the configuration block and uses it to create a ledger resources object.
* If the configuration includes consortium information, the chain is the system chain. The function calls newChainSupport\(\).
* If the configuration contains no consortium information, the chain is an application chain. The function likewise calls newChainSupport\(\) to create the chain support structure, then calls the chain's start\(\) method to start it.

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
