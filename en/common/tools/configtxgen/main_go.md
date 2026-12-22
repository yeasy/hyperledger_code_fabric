#### configtxgen

> Source version: Fabric 1.4 and earlier

configtxgen is an offline tool whose entry point is main.go. Its main functions are to:

* Generate the genesis block required to start an orderer and inspect the block contents.
* Generate the configuration transaction required to create a channel and inspect the transaction contents.
* Generate configuration transactions that update anchor peers.
* Print the definition of an organization in configtx.yaml.

The `-configPath` flag specifies the directory containing configtx.yaml. Without it, configtxgen searches only the directory in the `$FABRIC_CFG_PATH` environment variable if that variable is set. Otherwise, it searches the current directory and then `/etc/hyperledger/fabric`.

The main function first calls `factory.InitFactories(nil)` to initialize BCCSP with default options. It then loads configtx.yaml and calls the function that corresponds to each flag.

| Flag | Function | Purpose |
| --- | --- | --- |
| `-outputBlock` | doOutputBlock | Generates a genesis block |
| `-outputCreateChannelTx` | doOutputChannelCreateTx | Generates a channel creation transaction |
| `-inspectBlock` | doInspectBlock | Prints the block contents as JSON |
| `-inspectChannelCreateTx` | doInspectChannelCreateTx | Prints the transaction contents as JSON |
| `-outputAnchorPeersUpdate` | doOutputAnchorPeersUpdate | Generates a transaction that updates anchor peers |
| `-printOrg` | doPrintOrg | Prints an organization's definition as JSON |

Operations that generate blocks or transactions also use the `-profile` flag, which defaults to SampleInsecureSolo, and the `-channelID` flag.

##### doOutputBlock

* Checks the configuration. A missing Orderer section causes an error. A missing Consortiums section causes only a warning, but the resulting block cannot be used to start an orderer.
* Calls the `GenesisBlockForChannel(channelID)` method of `encoder.New(config)` to generate the genesis block for the specified channel. The block's primary data is a ConfigEnvelope struct.
* Writes the block to the specified path.

##### doOutputChannelCreateTx

* Calls `encoder.MakeChannelCreationTransaction` to generate the channel creation transaction, which is not yet signed. If `-channelCreateTxBaseProfile` specifies a system channel configuration, it calls `encoder.MakeChannelCreationTransactionWithSystemChannelContext` instead, which allows parameters outside the Application section to be changed.
* Writes the transaction to the specified path.

##### doOutputAnchorPeersUpdate

Generates a CONFIG_UPDATE transaction that updates anchor peers and writes it to the specified path. The `-asOrg` flag specifies the organization. Because the version numbers in the read and write sets are fixed, the transaction works only for a channel created in the default way, and only for the first update.
