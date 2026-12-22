### package.go

> Source version: Fabric 1.4 and earlier

Handles the `peer chaincode package` command, which packages a chaincode into a local file for `peer chaincode install`.

For example,

```bash
peer chaincode package -n test_cc -p github.com/hyperledger/fabric/examples/chaincode/go/example02/cmd -v 1.0 -s -S test_cc_1.0.pkg
```

The handler, `chaincodePackage()`, calls `InitCmdFactory()` to initialize Signer and other structures. The main steps that follow are listed below.

* It builds a ChaincodeSpec and a ChaincodeDeploymentSpec (CDS) that includes the code from the command arguments.
* With `-s`, it puts the CDS and the instantiation policy into a SignedChaincodeDeploymentSpec and wraps that in an Envelope structure. `-i` gives the instantiation policy, which by default requires the signature of an admin of the local organization. If `-S` is also given, it adds a signature by the local identity.
* It writes the result to the given file. Without `-s`, the file contains the CDS itself.
