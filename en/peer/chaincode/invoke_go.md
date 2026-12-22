### invoke.go

> Source version: Fabric 1.4 and earlier

Handles the `peer chaincode invoke` command, which calls a chaincode and submits a transaction.

For example,

```bash
peer chaincode invoke -C mychannel -n test_cc -c '{"Args":["invoke","a","b","10"]}' -o orderer0:7050
```

The handler, `chaincodeInvoke()`, calls `InitCmdFactory()` to initialize EndorserClient, Signer, BroadcastClient, and other structures. It then calls `chaincodeInvokeOrQuery()`, which is described in [common.go](common_go.md).

* If the endorsement policy needs endorsements from several organizations, use several `--peerAddresses` arguments to name the peers of those organizations.
* The command returns once it has sent the transaction to the orderer. At that point the transaction has not been committed to the ledger, and it may still be marked invalid during validation. With `--waitForEvent`, the command waits for the transaction to be committed before it returns.
