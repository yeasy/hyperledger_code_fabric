## Orderer Startup

> Source version: Fabric 1.4 and earlier, update pending

The `main()` function in the `orderer` package starts the orderer by calling `Main()` in the `orderer/common/server` package.

The key code follows.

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

Startup consists of two phases, configuration initialization and the main startup sequence.

* config.Load() reads configuration settings from the local configuration file and environment variables and builds a configuration tree.
* initializeLoggingLevel(conf) sets the logging level.
* initializeLocalMsp(conf) configures the MSP structure.
* Start() performs the main startup tasks.

### Overview

The Start() function in the `orderer/common/server` package handles the main startup sequence, as shown below.

![Orderer startup overview](_images/orderer_common_server_Start.png)

Start() initializes the structures the gRPC service needs, then starts the service.

The key code follows.

```go
func Start(cmd string, conf *config.TopLevel) {
	logger.Debugf("Start()")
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

The sequence has two main steps.

* Initialize the gRPC service structures.
* Start the gRPC service.


### Initializing the gRPC Service Structures

Initialization creates an MSP signer, initializes a Registrar to manage the ledgers, starts the consensus process, and creates the gRPC server structure.

The key steps follow.

```go
signer := localmsp.NewSigner() // Initialize the signer
manager := initializeMultichannelRegistrar(conf, signer, tlsCallback) // Initialize the ledger manager (Registrar)
```

The most important function is `initializeMultichannelRegistrar(conf, signer)`. Its key code follows.

```go
func initializeMultichannelRegistrar(conf *config.TopLevel, signer crypto.LocalSigner, callbacks ...func(bundle *channelconfig.Bundle)) *multichannel.Registrar {
	// Create a factory for ledger operations
	lf, _ := createLedgerFactory(conf)

	// On first startup, create the local ledger for the system channel by default
	if len(lf.ChainIDs()) == 0 {
		logger.Debugf("There is no chain, hence we must be in bootstrapping")
		initializeBootstrapChannel(conf, lf)
	} else {
		logger.Info("Not bootstrapping because of existing chains")
	}
	// Initialize the consensus plugins, which interact with the backend queue
	consenters := make(map[string]consensus.Consenter)
	consenters["solo"] = solo.New()
	consenters["kafka"] = kafka.New(conf.Kafka.TLS, conf.Kafka.Retry, conf.Kafka.Version, conf.Kafka.Verbose)

	// Create the ledger manager (Registrar) and start the consensus process
	return multichannel.NewRegistrar(lf, consenters, signer, callbacks...)
}
```

The function uses the supplied configuration and signer to perform the following steps.

* Create a factory for ledger operations.
* On first startup, initialize the system channel structures from the specified system genesis block file.
* Initialize both consensus plugins, `solo` and `kafka`.
* `multichannel.NewRegistrar(lf, consenters, signer)`
scans the local ledger data, creates a Registrar, and starts a consensus process (such as Kafka ordering) for each ledger. At this point, at least the system channel exists.

*Note: The Registrar, defined in the `orderer.common.multichannel` package, is the central data structure in the orderer. It manages all of the orderer's ledgers, consensus plugins, and related data structures.*


#### Creating the Registrar and Starting Consensus

The `NewRegistrar(lf, consenters, signer)` function in the `orderer.common.multichannel` package initializes key data structures, including chain support and message processors, and starts the consensus process for each ledger.

The key code follows.

```go
existingChains := ledgerFactory.ChainIDs()
for _, chainID := range existingChains { // Start consensus for all local ledgers
	if _, ok := ledgerResources.ConsortiumsConfig(); ok { // System ledger (created automatically on first startup by default)
		chain := newChainSupport(r, ledgerResources, consenters, signer)
		chain.Processor = msgprocessor.NewSystemChannel(chain, r.templator, msgprocessor.CreateSystemChannelFilters(r, chain))
		r.chains[chainID] = chain
		r.systemChannelID = chainID
		r.systemChannel = chain
		defer chain.start() // Start consensus
	else // Application ledger
		chain := newChainSupport(r, ledgerResources, consenters, signer)
		r.chains[chainID] = chain
		chain.start()  // Start consensus
	}
```

The `chain.start()` method starts the consensus process. With the Kafka consensus plugin, it ultimately launches `startThread()` from the `orderer.consensus.kafka` package in a goroutine that runs continuously in the background.

```go
func (chain *chainImpl) Start() {
	go startThread(chain)
}
```

The `startThread()` function configures and starts the consensus service for the specified ledger. The key code follows.

```go
// Create a Producer
chain.producer, err = setupProducerForChannel(chain.consenter.retryOptions(), chain.haltChan, chain.SharedConfig().KafkaBrokers(), chain.consenter.brokerConfig(), chain.channel)
// Send a CONNECT message to Kafka and exit if the operation fails
sendConnectMessage(chain.consenter.retryOptions(), chain.haltChan, chain.producer, chain.channel)

// Create a Consumer for the corresponding Kafka topic
chain.parentConsumer, err = setupParentConsumerForChannel(chain.consenter.retryOptions(), chain.haltChan, chain.SharedConfig().KafkaBrokers(), chain.consenter.brokerConfig(), chain.channel)
// Configure a PartitionConsumer to read messages from the specified partition
chain.channelConsumer, err = setupChannelConsumerForChannel(chain.consenter.retryOptions(), chain.haltChan, chain.parentConsumer, chain.channel, chain.lastOffsetPersisted+1)

// Continuously read and process messages from the chain's Kafka partition
chain.processMessagesToBlocks()
```

The main steps are as follows.

* Create a Producer that connects to the Kafka cluster and send a CONNECT message.
* Create a Consumer for the corresponding topic and configure a PartitionConsumer to read messages from the specified partition.
* Process messages from the chain's Kafka partition in a loop. For details, see [How an Orderer Processes Ordered Messages](https://github.com/yeasy/hyperledger_code_fabric/blob/master/process/orderer_consume_msg.md).

### Starting the gRPC Service

The orderer initializes the gRPC service structures, registers the service, and starts listening for requests.

```go
// Initialize the gRPC server structure
server := NewServer(manager, signer, &conf.Debug)

// Create the gRPC service connection
grpcServer := initializeGrpcServer(conf)

// Register and start the gRPC service
ab.RegisterAtomicBroadcastServer(grpcServer.Server(), server)
grpcServer.Start()
```

The key function, `NewServer(manager, signer, &conf.Debug)`, resides in the `orderer.common.server` package. It initializes the gRPC service structures and associates them with the handlers for the two gRPC calls, [Deliver()](https://github.com/yeasy/hyperledger_code_fabric/blob/master/process/orderer_deliver.md) and [Broadcast()](https://github.com/yeasy/hyperledger_code_fabric/blob/master/process/orderer_broadcast.md).

```go
// NewServer creates an ab.AtomicBroadcastServer based on the broadcast target and ledger Reader
func NewServer(r *multichannel.Registrar, _ crypto.LocalSigner, debug *localconfig.Debug) ab.AtomicBroadcastServer {
	s := &server{
		dh:    deliver.NewHandlerImpl(deliverSupport{Registrar: r}),
		bh:    broadcast.NewHandlerImpl(broadcastSupport{Registrar: r}),
		debug: debug,
	}
	return s
}
```
