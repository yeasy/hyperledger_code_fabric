## main.go

> Source version: Fabric 1.4 and earlier

The main service and entry point for all peer commands.

Each subpackage handles its corresponding subcommands. Examples include

* node for node subcommands
* chaincode for chaincode subcommands
* channel for channel subcommands

The main function registers the subcommands and initializes the configuration to prepare the execution environment. It performs the following steps.

* Calls mainCmd.AddCommand\(\) to register each subcommand.
* Calls InitConfig\(\) to read peer command settings from local YAML files, environment variables, and command-line options.
* Calls InitCrypto\(\) to load the local MSP configuration files and BCCSP settings and initialize the MSP. Initialization creates a local bccspmsp structure (msp.mspimpl.go), then initializes it with the locally loaded MSP material, including certificates and private keys, and the BCCSP settings.
* Finally, calls mainCmd.Execute\(\) to run the specified peer command. For example, the startup script in the Fabric peer Docker image automatically runs peer node start to start the peer.

The peer reads the path to its MSP files from `peer.mspConfigPath`. It resolves relative paths against the configuration file's directory. The default is $FABRIC\_CFG\_PATH/msp. The `peer.localMspId` setting specifies the mspID and defaults to DEFAULT. The peer reads the BCCSP settings from `peer.BCCSP`.

### MSP Initialization

![MSP configuration structure](_images/mspconfig.png)

The InitCrypto method in peer/common/common.go initializes the MSP.

```go
func InitCrypto(mspMgrConfigDir string, localMSPID string) error {
    // Init the BCCSP
    var bccspConfig *factory.FactoryOpts
    err := viperutil.EnhancedExactUnmarshalKey("peer.BCCSP", &bccspConfig)
    if err != nil {
        return fmt.Errorf("Could not parse YAML config [%s]", err)
    }

    err = mspmgmt.LoadLocalMsp(mspMgrConfigDir, bccspConfig, localMSPID)
    if err != nil {
        return fmt.Errorf("Fatal error when setting up MSP from directory %s: err %s\n", mspMgrConfigDir, err)
    }

    return nil
}
```

The default BCCSP configuration comes from `peer.BCCSP`. The following example shows the settings.

```yaml
BCCSP:
        Default: SW
        SW:
            # TODO: The default Hash and Security level needs refactoring to be
            # fully configurable. Changing these defaults requires coordination
            # SHA2 is hardcoded in several places, not only BCCSP
            Hash: SHA2
            Security: 256
            # Location of Key Store, can be subdirectory of SbftLocal.DataDir
            FileKeyStore:
                # If "", defaults to 'mspConfigPath'/keystore
                # TODO: Ensure this is read with fabric/core/config.GetPath() once ready
                KeyStore:
```

The LoadLocalMsp method in msp/mgmt/mgmt.go imports the MSP files and settings. LoadLocalMsp first reads the files and prepares the configuration, then uses that configuration to initialize the MSP.

First, it calls GetLocalMspConfig in msp/cofnigbuilder.go, which in turn calls getMspConfig. The getMspConfig method imports all supplied PEM-encoded certificate and key files. It also looks for config.yaml in the MSP configuration directory and reads the OUIdentifier information.

Next, `GetLocalMSP().Setup(conf)` applies the configuration. GetLocalMSP\(\) calls msp.NewBccspMsp\(\) to create an msp.bccspmsp object. The Setup method in msp/mspimpl.go then populates the msp.bccspmsp object with the loaded certificates and other settings.

This completes MSP initialization.
