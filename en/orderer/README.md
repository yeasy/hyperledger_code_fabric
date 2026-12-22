# orderer

> Source version: Fabric v3.1.5

The `orderer` directory implements the orderer, which receives transactions, determines their order, creates blocks and delivers them to peers. **An orderer does not execute transactions or check endorsements.** For the overall process, see [How the Ordering Service Works](../process/orderer_workflow.md).

### Common Packages

| Package | Function | Details |
|---|---|---|
| `orderer/common/server` | Starts the node | [Startup](../process/orderer_start.md) |
| `orderer/common/broadcast` | Receives transactions | [Broadcast calls](../process/orderer_broadcast.md) |
| `orderer/common/msgprocessor` | Checks the size, signature and permission of transactions | [Broadcast calls](../process/orderer_broadcast.md) |
| `orderer/common/multichannel` | Manages channels and writes blocks | [Processing ordered messages](../process/orderer_consume_msg.md) |
| `orderer/common/blockcutter` | Cuts blocks by count and size | [Processing ordered messages](../process/orderer_consume_msg.md) |
| `orderer/common/channelparticipation` | The HTTP interface for joining and removing channels | [Creating a channel](../process/channel_create.md) |
| `orderer/common/follower` | Followers, which synchronize blocks without taking part in consensus | [Creating a channel](../process/channel_create.md) |
| `orderer/common/cluster` | Communication between orderers | [Startup](../process/orderer_start.md) |
| `orderer/common/throttle` | Limits the request rate of clients | [Broadcast calls](../process/orderer_broadcast.md) |

### Consensus

`orderer/consensus/consensus.go` defines the interfaces for consensus plugins:

* `Consenter` creates a `Chain` for a channel.
* `Chain` is the consensus instance of one channel. `Order()` receives normal transactions and `Configure()` receives config transactions.
* `ConsenterSupport` provides functions for the plugins, such as cutting, signing and writing blocks.

There are two implementations:

* **`etcdraft`** uses the Raft protocol. It tolerates the failure of fewer than half of the nodes but does not protect against malicious nodes.
* **`smartbft`** uses the SmartBFT protocol. It tolerates malicious behavior by fewer than one third of the nodes. It was introduced in v3.0 and requires the `V3_0` channel capability.

Solo and Kafka were removed in v3.0.

For Fabric 1.4 and earlier, see the [appendix](../legacy/README.md).
