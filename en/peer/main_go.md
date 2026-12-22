## main.go

> Source version: Fabric 1.4 and earlier

The entry point for all `peer` commands.

`main()` sets the environment variable prefix to `CORE_`, calls `mainCmd.AddCommand()` to register five subcommands, and then calls `mainCmd.Execute()` to run the command entered by the user. Each subcommand is handled in its own subpackage.

* version prints version information.
* node manages the peer node.
* chaincode operates on chaincodes.
* logging reads and changes log levels. Its package is clilogging.
* channel operates on channels.

For example, the peer Docker image runs `peer node start` by default, which enters the node subpackage.

Every subcommand except version calls `common.InitCmd()` through cobra's `PersistentPreRun` to prepare the environment before it runs.

* `InitConfig()` finds and reads `core.yaml`. Environment variables and command-line options can override its settings.
* Logging is initialized from the environment variables `FABRIC_LOGGING_SPEC` and `FABRIC_LOGGING_FORMAT`.
* `InitCrypto()` reads the MSP files and the BCCSP settings and initializes the local MSP.

`peer.mspConfigPath` sets the MSP directory. A relative path is resolved against the directory that contains `core.yaml`, and the sample value is `msp`. `peer.localMspId` sets the MSP ID, and the sample value is `SampleOrg`.

### MSP Initialization

The figure below maps the contents of the MSP directory to the MSPConfig fields they fill. The private key is not copied into the configuration; BCCSP looks it up by the signing certificate.

![How MSP directory files map to MSPConfig fields](_images/mspconfig.svg)

`InitCrypto()` in `peer/common/common.go` initializes the MSP. The main code is shown below, without the checks on the directory and the MSP ID.

```go
func InitCrypto(mspMgrConfigDir, localMSPID, localMSPType string) error {
    var err error
    // ...

    // Init the BCCSP
    SetBCCSPKeystorePath()
    var bccspConfig *factory.FactoryOpts
    err = viperutil.EnhancedExactUnmarshalKey("peer.BCCSP", &bccspConfig)
    if err != nil {
        return errors.WithMessage(err, "could not parse YAML config")
    }

    err = mspmgmt.LoadLocalMspWithType(mspMgrConfigDir, bccspConfig, localMSPID, localMSPType)
    if err != nil {
        return errors.WithMessage(err, fmt.Sprintf("error when setting up MSP of type %s from directory %s", localMSPType, mspMgrConfigDir))
    }

    return nil
}
```

The BCCSP configuration comes from `peer.BCCSP`. The sample settings are shown below, without the PKCS11 section.

```yaml
BCCSP:
    Default: SW
    SW:
        # TODO: The default Hash and Security level needs refactoring to be
        # fully configurable. Changing these defaults requires coordination
        # SHA2 is hardcoded in several places, not only BCCSP
        Hash: SHA2
        Security: 256
        # Location of Key Store
        FileKeyStore:
            # If "", defaults to 'mspConfigPath'/keystore
            KeyStore:
```

`LoadLocalMspWithType()` in `msp/mgmt/mgmt.go` loads the MSP in two steps.

* It reads the configuration. For the default MSP type, `bccsp`, this ends in `getMspConfig()` in `msp/configbuilder.go`, which reads PEM files such as the signing certificate, CA certificates, admin certificates, certificate revocation lists, and TLS CA certificates. It also reads the organizational unit (OU) and NodeOUs settings from `config.yaml`. The private key is not read here. BCCSP later looks it up in the key store by the certificate's public key.
* It initializes the MSP. `GetLocalMSP()` creates a `bccspmsp` object and wraps it in a cache. `Setup()` in `msp/mspimpl.go` then writes the configuration from the first step into that object.
