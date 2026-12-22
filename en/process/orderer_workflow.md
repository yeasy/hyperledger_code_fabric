## Ordering Service Fundamentals and Workflow

> Source version: Fabric v3.1.5

The ordering service receives transactions from clients, fixes their order on each channel, groups them into blocks and delivers the blocks to peers. **It only orders transactions. It does not run chaincode or decide whether a transaction is valid.** Peers do that.

The diagram compares the path of a transaction under the two consensus types. They differ in which nodes receive the transaction, who checks the block and how many signatures the block carries.

![The path of a transaction on Raft and SmartBFT channels](_images/orderer_workflow.svg)

### External Interfaces

An ordering node (orderer) implements the `AtomicBroadcast` gRPC service, which has two bidirectional streaming methods:

* `Broadcast`: clients submit transactions or config updates. See [How an Orderer Handles Broadcast Requests](orderer_broadcast.md).
* `Deliver`: peers or clients pull a range of blocks. See [How an Orderer Handles Deliver Requests](orderer_deliver.md).

A separate admin service handles joining, removing and listing channels. Since v3.1.2, it can also submit config updates and fetch blocks.

### Channels and Consenters

Each orderer manages its channels through `orderer/common/multichannel/registrar.go#Registrar`. On a channel, an orderer has one of two roles:

* **Consenter:** It takes part in consensus and has an `orderer/common/multichannel/chainsupport.go#ChainSupport` object. This object holds the channel configuration, ledger, message processor, block cutter, block writer and consensus module.
* **Follower:** It does not take part in consensus. It only pulls blocks from other orderers, through `orderer/common/follower/follower_chain.go#Chain`.

A follower does not serve `Broadcast` or `Deliver` requests. When a config block shows that the follower has become a consenter, it calls `orderer/common/multichannel/registrar.go#Registrar.SwitchFollowerToChain()` to change roles. A Raft consenter that is removed from a channel becomes a follower through `Registrar.SwitchChainToFollower()`. A SmartBFT consenter that is removed only stops taking part in consensus. It becomes a follower after a restart.

Consensus modules are plugins that implement the `orderer/consensus/consensus.go#Chain` interface. `ConsensusType` in the channel configuration selects the plugin:

| | Raft | SmartBFT |
|---|---|---|
| Configuration value | `etcdraft` | `BFT` |
| Source directory | `orderer/consensus/etcdraft` | `orderer/consensus/smartbft` |
| Faults tolerated | Crashes | Crashes and malicious behavior |
| Faulty nodes tolerated | Fewer than half | Fewer than one third |
| Signatures on a block | One orderer | A quorum of nodes |
| Channel capability | No special requirement | `V3_0` |

### The Path of a Transaction

1. The client sends the endorsed transaction to the ordering service. With Fabric Gateway, a peer submits it for the client.
    * On a Raft channel, it goes to one orderer. If that orderer is unavailable, the gateway tries another.
    * On a SmartBFT channel, `internal/pkg/gateway/submit.go` sends it to every orderer and returns once a quorum has accepted it. A single node might drop the transaction, so relying on one node is not enough.
2. The orderer checks the message size, the signer's certificate and the write policy of the channel, then passes the message to the consensus module.
3. The consensus module orders the messages and creates blocks. See [How an Orderer Processes Ordered Messages](orderer_consume_msg.md).
4. Each consenter appends the block to its own ledger.
5. Peers pull the block through `Deliver`. See [Committing Transactions on a Peer](peer_commit.md).

### Cutting Blocks

A config transaction always has a block of its own. The leader groups normal transactions and cuts a block when any of these limits is reached.

| Limit | Setting used by Raft | Setting used by SmartBFT |
|---|---|---|
| Number of messages | `BatchSize.MaxMessageCount` | `BatchSize.MaxMessageCount` |
| Number of bytes | `BatchSize.PreferredMaxBytes` | `BatchSize.AbsoluteMaxBytes` |
| Waiting time | `BatchTimeout` | `SmartBFT.RequestBatchMaxInterval` |

**After a migration from Raft to SmartBFT, `PreferredMaxBytes` and `BatchTimeout` no longer control block cutting.** Review the corresponding SmartBFT settings.

### Differences from Earlier Versions

* **v2.5:** The source still contains the deprecated Solo and Kafka modules. There is no SmartBFT. The system channel is still supported.
* **v1.4:** Early 1.4 releases mainly used Kafka, and 1.4.1 introduced Raft. With Kafka, each orderer reads messages from a Kafka partition and cuts blocks on its own. TTC messages make all orderers cut at the same position on a timeout.

For the full v1.4 analysis, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/orderer_workflow.md).
