### list.go

> Source version: Fabric 1.4 and earlier

Handles the `peer chaincode list` command by executing an operation in the specified chaincode.

For example,

```bash
peer chaincode list --installed -C mychannel
```

The command calls getChaincodes.

It first calls InitCmdFactory to initialize Endosermentclient, Signer, and other structures. This step is similar for all chaincode subcommands, though some initialize different structures.

The supplied arguments determine which proposal to create. To list installed chaincode, the function calls CreateGetInstalledChaincodesProposal. To list chaincode instantiated on a channel, it calls CreateGetChaincodesProposal.

After signing the proposal, the function uses endorserClient to send it to the specified peer.

It then receives and prints the result.
