### query.go

> Source version: Fabric 1.4 and earlier

Handles the `peer chaincode query` command, which calls a chaincode and prints the result it returns.

For example,

```bash
peer chaincode query -C mychannel -n test_cc -c '{"Args":["query","a"]}'
```

The handler, `chaincodeQuery()`, calls `InitCmdFactory()` to initialize EndorserClient, Signer, and other structures. It then calls `chaincodeInvokeOrQuery()`, which is described in [common.go](common_go.md).

Unlike invoke, query creates no transaction and does not connect to the orderer. It only prints the result returned by one peer. Even if the chaincode writes data, the ledger is not changed.
