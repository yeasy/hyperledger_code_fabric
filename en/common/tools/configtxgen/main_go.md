#### configtxgen

> Source version: Fabric 1.4 and earlier

configtxgen is a key offline utility with three main functions:

* Generate the initial block required to start an orderer and inspect the block contents.
* Generate the configuration transaction required to create a channel and inspect the transaction contents.
* Generate configuration updates for anchor peers.

By default, configtxgen looks for the configtx.yaml configuration file in the directory specified by the `$FABRIC_CFG_PATH` environment variable, the current directory, and `/etc/hyperledger/fabric`, in that order. It reads the first file it finds.

The entry point is in main.go.

The core logic is straightforward:

* First, `factory.InitFactories(nil)` loads the BCCSP configuration.
* Next, `config := genesisconfig.Load(profile)` loads the configtx.yaml configuration file.
* The tool then performs the operations specified by the command-line arguments.


```go
func main() {
	var outputBlock, outputChannelCreateTx, profile, channelID, inspectBlock, inspectChannelCreateTx, outputAnchorPeersUpdate, asOrg string

	flag.StringVar(&outputBlock, "outputBlock", "", "The path to write the genesis block to (if set)")
	flag.StringVar(&channelID, "channelID", provisional.TestChainID, "The channel ID to use in the configtx")
	flag.StringVar(&outputChannelCreateTx, "outputCreateChannelTx", "", "The path to write a channel creation configtx to (if set)")
	flag.StringVar(&profile, "profile", genesisconfig.SampleInsecureProfile, "The profile from configtx.yaml to use for generation.")
	flag.StringVar(&inspectBlock, "inspectBlock", "", "Prints the configuration contained in the block at the specified path")
	flag.StringVar(&inspectChannelCreateTx, "inspectChannelCreateTx", "", "Prints the configuration contained in the transaction at the specified path")
	flag.StringVar(&outputAnchorPeersUpdate, "outputAnchorPeersUpdate", "", "Creates an config update to update an anchor peer (works only with the default channel creation, and only for the first update)")
	flag.StringVar(&asOrg, "asOrg", "", "Performs the config generation as a particular organization, only including values in the write set that org (likely) has privilege to set")

	flag.Parse()

	logging.SetLevel(logging.INFO, "")

	logger.Info("Loading configuration")
	factory.InitFactories(nil)
	config := genesisconfig.Load(profile)

	if outputBlock != "" {
		if err := doOutputBlock(config, channelID, outputBlock); err != nil {
			logger.Fatalf("Error on outputBlock: %s", err)
		}
	}

	if outputChannelCreateTx != "" {
		if err := doOutputChannelCreateTx(config, channelID, outputChannelCreateTx); err != nil {
			logger.Fatalf("Error on outputChannelCreateTx: %s", err)
		}
	}

	if inspectBlock != "" {
		if err := doInspectBlock(inspectBlock); err != nil {
			logger.Fatalf("Error on inspectBlock: %s", err)
		}
	}

	if inspectChannelCreateTx != "" {
		if err := doInspectChannelCreateTx(inspectChannelCreateTx); err != nil {
			logger.Fatalf("Error on inspectChannelCreateTx: %s", err)
		}
	}

	if outputAnchorPeersUpdate != "" {
		if err := doOutputAnchorPeersUpdate(config, channelID, outputAnchorPeersUpdate, asOrg); err != nil {
			logger.Fatalf("Error on inspectChannelCreateTx: %s", err)
		}
	}
}
```

##### doOutputBlock

Generates the initial block and saves it to the specified path.

* First, it calls provisional.New(config) to create a struct containing the startup parameters from the loaded configuration.
* It calls genesisBlock := pgen.GenesisBlockForChannel(channelID) to generate the block for the specified channel. The block's primary data is a ConfigEnvelope struct.
* It writes the block to a local file.

##### doOutputChannelCreateTx

Generates a transaction to create a new channel and saves it to the specified path.

* Retrieves information about the signing identity.
* Constructs the transaction to create the new channel.
* Writes the transaction to a local file.

##### doInspectBlock

Reads the block, parses its contents into a ConfigEnvelope struct, and prints the result.

##### doInspectChannelCreateTx

Reads the transaction file, parses its contents into a ConfigUpdateEnvelope struct, and prints the result.

##### doOutputAnchorPeersUpdate

Generates a ConfigUpdateEnvelope for an anchor peer update and saves it to the specified path.
