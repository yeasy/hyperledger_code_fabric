## How an Orderer Handles Broadcast Requests

> Source version: Fabric v3.1.5

Clients submit transactions and channel config updates to an orderer through `Broadcast`. Requests and responses use a bidirectional gRPC stream, so a client can send many messages in a row.

The entry point is `orderer/common/server/server.go`, which passes the stream to `orderer/common/broadcast/broadcast.go#Handler.Handle()`. That function reads messages one at a time, processes each with `Handler.ProcessMessage()` and returns the result, as the diagram shows.

![How an orderer handles Broadcast](_images/orderer_common_broadcast.svg)

### Finding the Channel

`orderer/common/multichannel/registrar.go#Registrar.BroadcastChannelSupport()` finds the `ChainSupport` for the channel ID in the channel header. `ClassifyMsg()` then determines the message type:

| Channel header type | Action |
|---|---|
| `CONFIG_UPDATE` | Process as a config update |
| `CONFIG` | Reject. Only orderers create these messages |
| `ORDERER_TRANSACTION` | Reject. No longer supported in v3.x |
| Any other type | Process as a normal message |

If the channel does not exist, or this node is only a follower, the orderer returns `BAD_REQUEST`.

### Checking Normal Messages

`orderer/common/msgprocessor/standardchannel.go#StandardChannel.ProcessNormalMsg()` first confirms that the channel is not in maintenance mode. It then applies the filters created by `CreateStandardChannelFilters()`:

1. `EmptyRejectRule` rejects empty messages.
2. `NewSizeFilter()` rejects messages larger than `BatchSize.AbsoluteMaxBytes`.
3. `NewExpirationRejectRule()` rejects signers whose certificates have expired. It is not created when `General.Authentication.NoExpirationChecks` is true.
4. `NewSigFilter()` checks that the signer satisfies the `/Channel/Writers` policy.

**An orderer does not check endorsements or the read-write set.** A transaction with too few endorsements still goes into a block. Peers later mark it as invalid.

If the message passes, `ProcessNormalMsg()` returns the config sequence at the time of the check. If the channel configuration changes while the message is queued, the consensus module uses this number to decide whether to check it again.

### Computing the New Configuration

`StandardChannel.ProcessConfigUpdateMsg()` handles config updates:

1. Apply the filters above.
2. `ProposeConfigUpdate()` checks that the signatures satisfy the modification policy of each changed item. It then computes the complete new configuration and increases the sequence number by 1.
3. The orderer wraps the new configuration in a `CONFIG` message and signs it.
4. Apply the filters to the new message. Then `orderer/common/msgprocessor/maintenancefilter.go#MaintenanceFilter.Apply()` checks the rules for consensus migration.

The second check is needed because the new message might exceed the size limit, or the orderer itself might lack write access to the channel.

### Maintenance Mode

A channel must enter maintenance mode before it migrates from Raft to SmartBFT. In this mode:

* Normal transactions are rejected with `SERVICE_UNAVAILABLE`.
* The signer of a config update must satisfy the `/Channel/Orderer/Writers` policy.

`MaintenanceFilter` only allows a migration from `etcdraft` to `BFT`, not the reverse.

### Submitting for Consensus

`ProcessMessage()` first calls `WaitReady()` on the consensus module. With Raft, this call blocks while the leader processes a config block, while too many blocks are in flight, or while the node catches up on blocks. This limits how fast clients can submit. With SmartBFT, `WaitReady()` returns at once, and the capacity of the request pool provides the limit.

The orderer then calls `Order()` for a normal message or `Configure()` for a config message. See [How an Orderer Processes Ordered Messages](orderer_consume_msg.md).

### Returning the Result

**`SUCCESS` only means that the consensus module accepted the message, not that the transaction is in a block.** An accepted message can still be lost if the leader fails. Clients should listen for the commit event and submit again after a timeout. If the same transaction is ordered twice, peers treat only the first copy as valid.

| Status | Cause |
|---|---|
| `SUCCESS` | The consensus module accepted the message |
| `BAD_REQUEST` | The channel does not exist, the message type is not supported, the message is too large, the certificate has expired, or the config update is invalid |
| `FORBIDDEN` | The signer does not have write access to the channel |
| `SERVICE_UNAVAILABLE` | The channel is in maintenance mode, there is no leader, or the consensus module has stopped |

After any status other than `SUCCESS`, the orderer closes the stream and the client must connect again.

### Differences from Earlier Versions

* **v2.5:** An orderer with a system channel forwards a message for an unknown channel to the system channel. A config update is treated as a request to create a channel, and a normal message is rejected with `NOT_FOUND`.
* **v1.4:** Channels can only be created by submitting a transaction to the system channel through `Broadcast`.

For the full v1.4 analysis, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/orderer_broadcast.md).
