# Core Workflows

A transaction goes through these four steps before it changes the ledger state. The chapters in this part cover Fabric v3.1.5.

1. [Invoke chaincode](cc_invoke.md). The client signs a proposal and sends it to the endorsing peers.
2. [Endorse the proposal](peer_endorse.md). Each peer simulates the transaction and signs its result.
3. [Order transactions](orderer_workflow.md). The client submits the endorsed transaction to the ordering service, which orders transactions on the channel and groups them into blocks.
4. [Validate and commit](peer_commit.md). Peers append the block to the ledger. Only valid transactions update the world state.

To learn how data is stored, queried and recovered, see [Ledger Storage and Recovery](ledger.md). To learn how to change a channel configuration and what decides whether the signatures are sufficient, see [Channel Configuration Updates and Policies](config_update.md). To learn how peers communicate and exchange private data, see [Gossip and Private Data Distribution](gossip.md). To learn how a client finds the peers that should endorse, see [Service Discovery](discovery.md). To build, debug and troubleshoot Fabric, see [Debugging and Troubleshooting](debugging.md).

When reading the source code, compare it with the transaction flow in the [latest](https://hyperledger-fabric.readthedocs.io/en/latest/txflow.html) and [1.4](https://hyperledger-fabric.readthedocs.io/en/release-1.4/txflow.html) Fabric documentation.
