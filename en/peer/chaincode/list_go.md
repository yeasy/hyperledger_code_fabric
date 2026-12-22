### list.go

> Source version: Fabric 1.4 and earlier

Handles the `peer chaincode list` command, which lists the chaincodes installed on a peer or instantiated on a channel.

For example,

```bash
peer chaincode list --installed
peer chaincode list --instantiated -C mychannel
```

Exactly one of `--installed` and `--instantiated` must be given.

The handler, `getChaincodes()`, calls `InitCmdFactory()` to initialize EndorserClient, Signer, and other structures. The main steps that follow are listed below.

* It creates a proposal that calls lscc, with `CreateGetInstalledChaincodesProposal()` for installed chaincodes or `CreateGetChaincodesProposal()` for instantiated ones.
* It signs the proposal and sends it to the peer through EndorserClient.
* It decodes the response into a ChaincodeQueryResponse structure and prints the chaincode information in it.
