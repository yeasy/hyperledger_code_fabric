## Creating a Channel

> Source version: Fabric v3.1.5

In v3.x, **creating a channel means joining orderers to it with a genesis block**. There is no system channel and no single node that handles creation requests. The administrator must join each consenter separately.

The diagram uses a Raft channel with three consenters. The channel can produce blocks only after a majority of them has joined.

![Orderers join one by one, and blocks start once a majority has joined](_images/channel_create.svg)

### Generating the Genesis Block

The administrator defines the channel in `configtx.yaml` and generates the genesis block with `configtxgen`:

```bash
configtxgen -profile SampleAppChannelEtcdRaft -channelID mychannel -outputBlock mychannel.block
```

`doOutputBlock()` in `cmd/configtxgen/main.go` calls `internal/configtxgen/encoder/encoder.go#NewBootstrapper()` to encode the configuration and writes the result to a file. The profile must contain both an orderer section and an application section.

Before joining, each organization should check the organizations, policies and consenter list in the genesis block.

### Joining the Orderers

Run `osnadmin` for each consenter:

```bash
osnadmin channel join --channelID mychannel --config-block mychannel.block -o orderer.example.com:9443 --ca-file ca.pem --client-cert client.pem --client-key client.key
```

`cmd/osnadmin/main.go` confirms that the channel ID in the block matches the argument. `internal/osnadmin/join.go#Join()` then sends the HTTP request `POST /participation/v1/channels` to the admin service of the node.

The admin service has its own listener, separate from the gRPC service for transactions. Enable TLS in production, which makes client certificates mandatory, because **any client that can reach the admin service can join or remove channels without a channel policy check**.

### How the Orderer Handles the Request

`orderer/common/channelparticipation/restapi.go#HTTPHandler.serveJoin()` reads the block, and `orderer/common/channelparticipation/validator.go#ValidateJoinBlock()` checks it:

* It must be a config block with a correct data hash.
* It must not contain consortiums. Otherwise it is treated as a system channel and rejected.
* It must contain an application section.

`orderer/common/multichannel/registrar.go#Registrar.JoinChannel()` then completes the join:

1. Confirm that this node has not already joined the channel and is not removing it.
2. Create the ledger and save the join block in the `pendingops` directory. If the node stops, it can resume after a restart.
3. Check whether this node is in the consenter list, which determines its role.

| Join block | Node is in the consenter list | Result |
|---|---|---|
| Genesis block | Yes | `createAsMember()` starts the node as a consenter at once |
| Genesis block | No | The node starts as a follower |
| A later config block | Yes | The node starts as a follower, pulls the existing blocks and then becomes a consenter |
| A later config block | No | The node starts as a follower |

### Adding a Raft Consenter

When [adding a node to an existing channel](https://hyperledger-fabric.readthedocs.io/en/latest/raft_configuration.html), keep it out of the consenter list until it has caught up.

1. Check that the new node’s organization is an orderer organization on the channel. If necessary, add the organization first.
2. Start the node. Run `osnadmin channel join` against its admin endpoint with the latest config block. Check that its role is `follower`, its status is `active` and its `height` has caught up with the other nodes.
3. Check that all the existing consenters are healthy, then [update the channel configuration](config_update.md) to add the new node to the consenter list. Verify that `consensusRelation` changes to `consenter` and that the channel continues to produce blocks.

Expanding from three to four consenters raises the quorum from two to three. If the fourth node is still catching up when the list changes and one of the original nodes goes offline, only two can vote.

### Checking the Result

A successful join returns HTTP status 201 and the channel information:

* `consensusRelation` is the role: `consenter` or `follower`. A consenter that joins with a later config block is shown as `consenter` even while it is still pulling blocks.
* `status` is the state: `active` for normal operation, or `onboarding` while the node pulls existing blocks.
* `height` is the local block height.

Query each node separately. Use the same admin endpoint and TLS options as for `join`.

```bash
osnadmin channel list --channelID mychannel -o orderer.example.com:9443 --ca-file ca.pem --client-cert client.pem --client-key client.key
```

Without `--channelID`, the command only lists the channels. **An `active` node alone does not mean the channel can produce blocks.** Raft needs a majority of consenters and SmartBFT needs a quorum.

`osnadmin channel remove` removes a channel and deletes its ledger from the node. Since v3.1.2, `osnadmin` also supports `update` and `fetch`, which submit config updates and download blocks.

Once the ordering cluster is running, join the peers. See [Joining a Channel](channel_join.md).

### Differences from Earlier Versions

* **v2.5:** It supports `osnadmin`, introduced in v2.3, and also channel creation through the system channel.
* **v1.4:** The only way is `peer channel create`. The client submits a config update to the ordering service, and the system channel generates the genesis block of the new channel.

`peer channel create` still exists in v3.1.5 but is deprecated. Orderers reject its request because the channel does not exist.

For the full v1.4 analysis, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/channel_create.md).
