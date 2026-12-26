## Packaging and Installing Chaincode

> Source version: Fabric v3.1.5

The system chaincode `_lifecycle` manages chaincode in four steps: package, install, approve and commit. **Installing only stores the package on one peer. It does not make the chaincode available on a channel.**

The diagram shows the scope of each step and where its result is written.

![The scope of each step in the chaincode lifecycle](_images/chaincode_lifecycle.svg)

This chapter covers the first two steps. For the other two, see [Approving and Committing a Chaincode Definition](cc_instantiate.md).

### Packaging

The examples use [the Go implementation of asset-transfer-basic](https://github.com/hyperledger/fabric-samples/tree/main/asset-transfer-basic/chaincode-go) in `fabric-samples`. Run the command from the root of that repository.

```bash
peer lifecycle chaincode package basic.tar.gz --path ./asset-transfer-basic/chaincode-go --lang golang --label basic_1.0
```

`internal/peer/lifecycle/chaincode/package.go#Packager.Package()` creates the package locally, without connecting to a peer. A package contains two files:

* `metadata.json`: the path, type and label of the chaincode
* `code.tar.gz`: the chaincode source code

For an external chaincode service, create a package of type `ccaas` without the source code. With the built-in `ccaas_builder`, the smallest `code.tar.gz` contains just `connection.json`. Include `META-INF/statedb` alongside it when the chaincode needs [CouchDB indexes](ledger.md).

The package ID consists of the label and the SHA-256 hash of the package, in the form `label:hash`. **Organizations can use different packages**, for example with different addresses for an external service.

### Installing

Install the package on every peer that needs to endorse:

```bash
peer lifecycle chaincode install basic.tar.gz
```

#### The Client Sends the Request

`internal/peer/lifecycle/chaincode/install.go#Installer.Install()` reads the package and builds a call to the `InstallChaincode` function of `_lifecycle`. It signs the proposal and sends it to the target peer.

The request names no channel and does not involve the ordering service.

#### The Peer Handles the Request

`core/chaincode/lifecycle/scc.go#SCC.Invoke()` checks the requester's permission. By default, the requester must be an administrator of the peer's organization. `core/chaincode/lifecycle/lifecycle.go#ExternalFunctions.InstallChaincode()` then installs the package:

1. Parse the package and confirm that its format is correct.
2. `core/chaincode/persistence/persistence.go#Store.Save()` saves the package to the local file system.
3. Build the chaincode, as described in [Chaincode Startup](chaincode_start.md#building-the-chaincode). If the build fails, delete the package and return an error.
4. Notify the lifecycle cache. If this organization has approved a committed definition that uses the package, the chaincode starts at once.

A successful installation returns the package ID, which you need when approving the chaincode definition.

A build may take a long time if it downloads dependencies. The time limit is the larger of `chaincode.installTimeout` and `chaincode.executetimeout`. The sample value of the former is 300 seconds.

### Querying

* `peer lifecycle chaincode queryinstalled` lists the installed packages and the channels that refer to them.
* `peer lifecycle chaincode getinstalledpackage` downloads an installed package.
* `peer lifecycle chaincode calculatepackageid` computes a package ID locally.

### Differences from Earlier Versions

* **v2.5:** The process is the same, but the old `peer chaincode install` command is still available.
* **v1.4:** The system chaincode `lscc` handles installation. The name and version are given at install time, and the chaincode is not built.

Since v3.0, peers no longer deploy `lscc`, and the old install command has been removed.

For the full v1.4 analysis, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/cc_install.md).
