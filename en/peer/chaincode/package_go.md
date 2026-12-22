### package.go

> Source version: Fabric 1.4 and earlier

Handles the `peer chaincode package` command by packaging the specified chaincode as a deployment specification.

For example,

```bash
$ peer chaincode package -n test_cc -c '{"Args":["init","a","100","b","200"]}' -p github.com/hyperledger/fabric/examples/chaincode/go/chaincode_example02 -v 1.0  test_cc_1.0.pkg
```

The command calls chaincodePackage.

It first calls InitCmdFactory to initialize Signer and other structures. This step is similar for all chaincode subcommands, though some initialize different structures.

The main steps that follow are as follows.

* Generates a ChaincodeSpec from the supplied arguments.
* Generates a ChaincodeDeploymentSpec (CDS).
* Uses the CDS and other information to create a signed ChaincodeDeploymentSpec and wraps it in an Envelop structure whose data is a SignedChaincodeDeploymentSpec.
* Writes the Envelop structure to the specified local file.
