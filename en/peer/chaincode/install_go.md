### install.go

> Source version: Fabric 1.4 and earlier

Handles the `peer chaincode install` command, which sends a chaincode install package to the given peer. The peer stores it as `name.version` in the chaincodes directory under `peer.fileSystemPath`, which is `/var/hyperledger/production/chaincodes/` by default.

For example,

```bash
peer chaincode install -n test_cc -p github.com/hyperledger/fabric/examples/chaincode/go/example02/cmd -v 1.0
```

#### installCmd

Creates the `peer chaincode install` command, whose handler is `chaincodeInstall()`.

#### chaincodeInstall

The install package is either built from local source code according to the command arguments or read from a package file (ccpackfile) given on the command line.

The overall process is as follows.

* It calls `InitCmdFactory()` to initialize EndorserClient, Signer, and other structures.
* If no package file is given, it builds a ChaincodeSpec (CS) from the command arguments and packages the local source code to get a ChaincodeDeploymentSpec (CDS).
* If a package file is given, it reads a CDS or a signed envelope from the file and checks that the chaincode name and version match the command arguments.
* It calls `install()`, which creates and signs an install proposal, sends it to the peer through EndorserClient, and checks the response status. The command can install to only one peer at a time.

The following diagram shows the overall process. Installation only writes the package to the file system of the target peer. No orderer is involved.

![How peer chaincode install works: get the package, send the proposal, write to the local file system](../_images/peer_chaincode_install.svg)

#### Generating the ChaincodeDeploymentSpec Structure

An install request contains two ChaincodeSpec layers, as shown below. The outer one names the system chaincode lscc, and the inner one describes the chaincode to install.

![ChaincodeInvocationSpec and ChaincodeDeploymentSpec in an install request](../_images/proto-peer-chaincode.svg)

The CodePackage field is binary data in .tar.gz format. It contains the chaincode source code and the packages it depends on.

#### Creating the Install Proposal

`install()` gets the serialized signing identity, creator, from the Signer and then creates the proposal.

```go
prop, _, err := utils.CreateInstallProposalFromCDS(msg, creator)
```

This calls `createProposalFromCDS()` in protos/utils/proputils.go. It creates a ChaincodeInvocationSpec that calls the system chaincode lscc with the arguments install and the serialized install package, and then creates a proposal from it. The transaction ID of the proposal is the SHA-256 hash of a random nonce concatenated with creator.
