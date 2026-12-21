## Ordering Service Fundamentals and Workflow

> Source version: Fabric 1.4 and earlier, update pending

In Hyperledger Fabric, the ordering service establishes a common transaction order for each channel. Committing peers then validate the transactions and update their ledgers.

The `fabric-orderer` module implements the ordering service. Most of its code resides in the `fabric/orderer` directory.

This example uses the Kafka consensus plugin.

### How It Works

An ordering service node (OSN), or orderer, acts as a proxy in the network. Multiple orderers connect to a Kafka cluster and use Kafka's consensus mechanism to order transactions and group them into blocks.


Each orderer maps each channel to a topic in the Kafka cluster. The topic name matches the channelID. Because orderers do not currently use Kafka's load balancing across topic partitions, each topic has only one partition by default (partition 0).

Each orderer also maintains a local ledger (blockchain) for each channel. The orderer divides the ordered transaction messages into distinct blocks, each containing a batch of messages.

### Core Workflow

![Core orderer workflow](_images/orderer_workflow.png)

* The client sends transaction information to the orderer's `Broadcast()` interface over a gRPC connection.
* When the orderer receives a request, it extracts, parses, and checks the message. If the message passes the checks, the orderer wraps it in a Kafka message and sends it through the Produce interface to the corresponding topic partition in the Kafka cluster.
* When the timer reaches BatchTimeout, the orderer sends a TTC-X block-cutting message to Kafka. No other condition triggers the TTC-X signal.

* The Kafka cluster maintains multiple topic partitions. Kafka uses a consensus algorithm to keep messages consistent once they are written to a partition. All orderers see the same message queue for that partition.
* By default, once an orderer starts, it also monitors the Kafka partitions corresponding to its local ledgers. It continuously pulls (Consume) new transaction messages from Kafka and processes them. Under certain conditions (receipt of a time-to-cut message or configuration message), it also groups messages into blocks.

### When to Cut a Block

When the orderer receives a TTC-X block-cutting message or a configuration transaction, it cuts the messages previously received from Kafka into blocks and writes them to the local ledger.
