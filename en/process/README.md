# Core Workflows

A client submits a transaction. When does the ledger state change? Follow a Fabric 1.x transaction through four steps.

1. [Invoke chaincode](cc_invoke.md). The client signs a proposal and sends it to the endorsing peers.
2. [Endorse the proposal](peer_endorse.md). Each peer simulates the transaction and signs its result.
3. [Order transactions](orderer_workflow.md). The client submits the endorsed transaction to the ordering service, which orders transactions on the channel and groups them into blocks.
4. [Validate and commit](peer_commit.md). Peers append the block to the ledger. Only valid transactions update the world state.

Compare the calls with the [Fabric 1.4 transaction flow](https://hyperledger-fabric.readthedocs.io/en/release-1.4/txflow.html).
