## How an Orderer Processes Ordered Messages

> Source version: Fabric v3.1.5

`Broadcast` passes each accepted message to the consensus module, which orders the messages, creates blocks and writes them to the ledger. Fabric v3.x provides two consensus modules: Raft and SmartBFT.

**Both create a block first and then agree on it.** The earlier Kafka module did the opposite. It ordered individual messages first, and each node then cut the blocks on its own.

### Raft

The Raft module uses the etcd Raft library. Each channel runs its own Raft cluster. The core is the main loop in `orderer/consensus/etcdraft/chain.go#Chain.run()`, as the diagram shows. The white boxes are goroutines, and the names on the lines are the Go channels between them.

![Goroutines and channels inside a Raft orderer](_images/orderer_raft_run.svg)

#### Receiving and Rechecking Messages

`Order()` and `Configure()` both call `orderer/consensus/etcdraft/chain.go#Chain.Submit()`, which sends the message to `submitC`:

* If this node is the leader, it processes the message itself.
* If it is a follower, `forwardToLeader()` sends the message to the leader.
* If there is no leader, the call returns an error.

The leader processes the message in `ordered()`. If the channel configuration has changed since the message was checked, the leader checks it again and drops it if it no longer qualifies.

#### Cutting Blocks

`orderer/common/blockcutter/blockcutter.go#receiver.Ordered()` applies these rules to normal messages:

* If the message itself is larger than `PreferredMaxBytes`, cut the pending messages first, then put this message in a block of its own.
* If adding the message would exceed `PreferredMaxBytes`, cut the pending messages first, then start a new batch with this message.
* If the number of messages reaches `MaxMessageCount`, cut immediately.

Any remaining messages are cut when `BatchTimeout` expires. The timer starts with the first pending message. It is not reset when a batch is cut for exceeding the size limit, so the next batch may be cut early.

For a config message, the leader cuts the pending messages first and then puts the config message in a block of its own.

#### Proposing Blocks

`propose()` calls `orderer/consensus/etcdraft/blockcreator.go#blockCreator.createNextBlock()` to build a block on top of the previous one, then passes it to the Raft node for replication. The leader can propose the next block before the previous one is committed.

The leader stops accepting messages, and `Broadcast` blocks, in these cases:

* The number of uncommitted blocks has reached `MaxInflightBlocks`.
* A config block is not yet committed, or a membership change is not yet complete.
* A new leader is still processing blocks left by the previous one.

A leader that loses its role drops any uncut messages and unproposed blocks, so clients might have to submit them again.

#### Persisting and Replicating

`orderer/consensus/etcdraft/node.go#node.run()` handles the output of the Raft library. It writes log entries to the WAL, sends committed entries to `applyC`, and then sends messages to the other nodes. It logs a warning if a WAL write takes longer than half the election timeout, because **a slow disk can trigger a new election**.

#### Writing to the Ledger

A log entry is committed once a majority of nodes has stored it. On each node, `apply()` reads the block from the entry and `writeBlock()` writes it to the ledger. `appliedIndex` records the position reached, so that a restart does not write a block twice.

`orderer/common/multichannel/blockwriter.go#BlockWriter` performs the write:

* `WriteBlock()` writes normal blocks asynchronously. It waits for the previous block to finish, so only one block is being written at a time.
* `WriteConfigBlock()` handles config blocks. It updates the channel configuration first and then writes the block synchronously.

Before the write, `addBlockSignature()` signs the block with the identity of this node. Blocks pulled from other nodes already have a signature and are not signed again. The same block therefore has the same transactions and header on every node, but the signature in its metadata may differ.

If a config block adds or removes a consenter, the leader also proposes a Raft membership change. It accepts messages again once the change is complete.

#### Snapshots and Catching Up

When the data written exceeds `SnapshotIntervalSize`, the node takes a snapshot and trims older log entries. A snapshot contains only the latest block, not the whole ledger.

If a lagging node receives a snapshot, `catchUp()` pulls the missing blocks one at a time from other nodes.

### SmartBFT

SmartBFT tolerates malicious nodes. A cluster of n nodes tolerates at most f = ⌊(n - 1) / 3⌋ faulty nodes, with a quorum of ⌈(n + f + 1) / 2⌉. For example, four nodes tolerate one faulty node and have a quorum of three.

The [SmartBFT library](https://github.com/hyperledger-labs/SmartBFT) implements the protocol, and `orderer/consensus/smartbft/chain.go#BFTChain` connects it to Fabric. The diagram uses four nodes, one of which does not respond.

![Four nodes agree on one block in a SmartBFT channel](_images/orderer_bft_decide.svg)

#### Receiving Requests

`orderer/consensus/smartbft/chain.go#BFTChain.Order()` checks the message again if necessary and adds it to the local request pool. SmartBFT does not use `blockcutter`. The leader takes a batch of requests from its own pool.

Clients usually send a transaction to all nodes, so every pool contains it. If the leader does not process it in time:

1. After `RequestForwardTimeout`, the node forwards the request to the leader.
2. After a further `RequestComplainTimeout`, the node complains about the leader. When enough nodes complain, the cluster performs a view change and replaces the leader.
3. After a further `RequestAutoRemoveTimeout`, the node removes the request from its pool.

A node also complains if it receives no heartbeat from the leader within `LeaderHeartbeatTimeout`.

The SmartBFT library can rotate the leader regularly, but Fabric v3.1.5 requires this feature to be off.

#### Reaching Consensus

1. **PrePrepare:** The leader builds a block with `orderer/consensus/smartbft/assembler.go#Assembler.AssembleProposal()` and broadcasts it.
2. **Prepare:** Each node calls `orderer/consensus/smartbft/verifier.go#Verifier.VerifyProposal()` to check the hash chain, the metadata, and the signature and access rights of every transaction. If the block passes, the node broadcasts a Prepare message.
3. **Commit:** After a quorum of Prepare messages, the node signs the block and broadcasts a Commit message.
4. A quorum of Commit messages completes consensus.

Each quorum includes the node's own message. **Every node verifies the block that the leader proposes.** Raft is different: followers trust the leader and do not check the block content.

#### Writing to the Ledger

`BFTChain.Deliver()` stores the collected signatures in the block metadata and writes the block through `BlockWriter`. The block already has signatures, so `BlockWriter` does not add its own.

When a peer receives the block, it checks the signatures against the `/Channel/Orderer/BlockValidation` policy. For SmartBFT channels, this policy requires signatures from a quorum of consenters. `configtxgen` calls `common/policies/bft.go#EncodeBFTBlockVerificationPolicy()` to write it when it generates the genesis block. A later config update that changes the consenters must include the matching new policy, or it is rejected. In the sample configuration for Raft, one orderer signature is enough.

A lagging node pulls blocks through a synchronizer. `General.Cluster.ReplicationPolicy` defaults to `consensus`, which selects `BFTSynchronizer`. It pulls blocks from one node and checks block headers against the others, so that the first node cannot withhold blocks unnoticed.

### Differences from Earlier Versions

* **v2.5:** It has Raft and the deprecated Solo and Kafka modules, but no SmartBFT. Raft works largely as it does in v3.1.5.
* **v1.4:** The Kafka module reads messages from a Kafka partition, and each node cuts blocks on its own.

For the full analysis of Kafka in v1.4, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/orderer_consume_msg.md).
