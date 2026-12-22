### invoke.go

> Source version: Fabric 1.4 and earlier

Handles the `peer chaincode invoke` command by executing an operation in the specified chaincode.

For example,

```bash
peer chaincode invoke -n test_cc -c '{"Args":["invoke","a","b","10"]}' -o orderer0:7050
```

The command calls chaincodeInvoke.

It first calls InitCmdFactory to initialize Endosermentclient, Signer, and other structures. This step is similar for all chaincode subcommands, though some initialize different structures.

It then calls chaincodeInvokeOrQuery.

chaincodeInvokeOrQuery performs the following main steps.

* Generates a ChaincodeSpec (CS).
* Generates a ChaincodeInvocationSpec (CIS) from the CS, chainID, signing identity, and other information.
* Generates a Proposal from the CIS and signs it.
* Uses endorserClient to send the signed proposal to the specified peer.
* Uses the Response to create a SignedTX and sends it to the orderer.
* On success, prints a success message. Because invoke is asynchronous, the command cannot retrieve the execution result.

Note the difference between invoke and query. A query returns the result and does not need to create a SignedTx or send it to the orderer.
