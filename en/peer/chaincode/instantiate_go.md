### instantiate.go

> Source version: Fabric 1.4 and earlier

Handles the `peer chaincode instantiate` command, which instantiates an installed chaincode on the given channel.

For example,

```bash
peer chaincode instantiate -C mychannel -n test_cc -c '{"Args":["init","a","100","b","200"]}' -o orderer0:7050 -v 1.0
```

Besides the arguments listed in the README, `--collections-config` gives a private data collection configuration.

#### instantiateCmd

Creates the `peer chaincode instantiate` command, whose handler is `chaincodeDeploy()`.

#### chaincodeDeploy

It first calls `InitCmdFactory()` to initialize EndorserClient, Signer, BroadcastClient, and other structures. It then calls `instantiate()`, which works as follows.

* It builds a ChaincodeSpec and a ChaincodeDeploymentSpec (CDS) from the command arguments. The CDS contains no code, because the peer uses the code installed locally.
* It creates a ChaincodeInvocationSpec that calls lscc. The arguments are deploy, the channel ID, the CDS, the endorsement policy, escc, vscc, and an optional private data collection configuration. It then creates a proposal from it.
* It signs the proposal and sends it to one peer through EndorserClient. While processing the proposal, the peer starts the chaincode container and runs the chaincode's `Init()` method.
* It creates a signed Envelope structure from the peer's response.

Finally, `chaincodeDeploy()` sends the envelope to the orderer through BroadcastClient.

The following diagram shows the overall process. The proposal goes to a single peer. The command ends when it receives SUCCESS, but the chaincode is not available until the block is committed.

![How peer chaincode instantiate works: get an endorsement, submit for ordering, validate and commit](../_images/peer_chaincode_instantiate.svg)
