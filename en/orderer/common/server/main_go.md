#### main.go

> Source version: Fabric 1.4 and earlier

When the orderer starts, its main function calls the `Main()` function defined here.

```go
// Main is the entry point of orderer process
func Main() {
	fullCmd := kingpin.MustParse(app.Parse(os.Args[1:]))

	// "version" command
	if fullCmd == version.FullCommand() {
		fmt.Println(metadata.GetVersionInfo())
		return
	}

	conf, err := localconfig.Load()
	if err != nil {
		logger.Error("failed to parse config: ", err)
		os.Exit(1)
	}
	initializeLogging()
	initializeLocalMsp(conf)

	prettyPrintStruct(conf)
	Start(fullCmd, conf)
}
```

The following figure shows the overall flow. The Registrar restores the channels in the ledger and starts the system channel last. Only then does the orderer register its service and handle requests.

![How an orderer starts: get the genesis block, create the ledger and gRPC server, set up channels, start serving](../../_images/orderer_common_server_Start.svg)

The functions perform the following tasks:

* localconfig.Load() reads settings from the local configuration file and environment variables. See [config.go](../localconfig/config_go.md).
* initializeLogging() configures logging based on the FABRIC_LOGGING_SPEC and FABRIC_LOGGING_FORMAT environment variables.
* initializeLocalMsp(conf) loads the local MSP based on the LocalMSPDir, LocalMSPID, and BCCSP settings in orderer.yaml.
* Start() performs the main startup tasks.

##### Start()

The main steps are as follows:

1. Get the bootstrap block, usually the genesis block of the system channel. If GenesisMethod is file, the block is read from the file specified by GenesisFile. If it is provisional, the block is generated on the spot from GenesisProfile.
2. Start the operations service, which provides endpoints for metrics and health checks, among others.
3. Call [createLedgerFactory()](util_go.md) to create a ledger factory, and create a local signer.
4. Call initializeGrpcServer() to listen on the address specified by ListenAddress and ListenPort and create a gRPC server.
5. If the consensus type is etcdraft, prepare cluster communication and, if necessary, replicate missing channel ledgers from other orderers.
6. Call initializeMultichannelRegistrar() to initialize the channels.
7. Call [NewServer()](server_go.md) to create the handlers for Broadcast and Deliver requests.
8. Register the AtomicBroadcast service and start the gRPC server to begin handling requests.

##### initializeMultichannelRegistrar

This function creates and initializes a [multichannel.Registrar](../multichannel/registrar_go.md) struct, the central point of access and control for the channels.

* If the ledger contains no channels, it writes the genesis block to the system channel's ledger.
* It calls multichannel.NewRegistrar() to create the Registrar.
* It creates the consensus modules (Consenters). It always creates solo and kafka, but creates etcdraft only if the system channel uses that consensus type.
* It calls the Registrar's Initialize() method to restore the channels that already exist in the ledger.
