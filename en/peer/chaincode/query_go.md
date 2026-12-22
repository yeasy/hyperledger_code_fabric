### query.go

> Source version: Fabric 1.4 and earlier

Handles the `peer chaincode query` command by querying a variable in the specified chaincode.

For example,

```bash
peer chaincode query -n test_cc -c '{"Args":["query","a"]}'
```

The command calls chaincodeQuery.

It first calls InitCmdFactory to initialize Endosermentclient, Signer, and other structures. This step is similar for all chaincode subcommands, though some initialize different structures.

It then calls chaincodeInvokeOrQuery.

chaincodeInvokeOrQuery performs the following main steps.

* Generates a ChaincodeSpec (CS).
* Generates a ChaincodeInvocationSpec (CIS) from the CS, chainID, signing identity, and other information.
* Generates a Proposal from the CIS and signs it.
* Uses endorserClient to send the signed proposal to the specified peer.
* On success, receives a ProposalResponse and prints proposalResp.Response.Payload.


Note the difference between invoke and query. A query returns the result and does not need to create a SignedTx or send it to the orderer.
