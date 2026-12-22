## Joining a Peer to a Channel

> Source version: Fabric v3.1.5

A peer must join a channel before it can store the channel's ledger and endorse its transactions. Joining only affects that peer. **It creates no transaction and does not involve the ordering service.**

A peer can join from the genesis block or from a ledger snapshot.

### Joining from the Genesis Block

Run this command:

```bash
peer channel join -b mychannel.block
```

If you do not have the genesis block, download it from the ordering service first. Without `-o`, the command fetches the block from a peer instead:

```bash
peer channel fetch 0 mychannel.block -c mychannel -o orderer.example.com:7050
```

#### The Client Sends the Request

`join()` in `internal/peer/channel/join.go` builds a call to the configuration system chaincode `cscc`, with `JoinChain` and the genesis block as arguments. `executeJoin()` signs the proposal and sends it to `ProcessProposal` on the target peer. The proposal names no channel, because the peer does not have the channel yet.

#### The Peer Handles the Request

After the checks described in [How a Peer Endorses a Proposal](peer_endorse.md), `core/scc/cscc/configure.go#PeerConfiger.InvokeNoShim()` handles the request:

1. Decode the genesis block and read the channel ID.
2. `validateConfigBlock()` checks the block format and confirms that this peer supports the capabilities that the channel requires.
3. Check the access control policy. By default, the requester must be an administrator of the peer's organization.
4. Call `core/peer/peer.go#Peer.CreateChannel()` to create the channel.

`CreateChannel()` performs these steps in order:

1. `core/ledger/ledgermgmt/ledger_mgmt.go#LedgerMgr.CreateLedger()` creates the ledger and commits the genesis block.
2. `createChannel()` creates the policy manager, MSPs, transaction validator and transient store from the channel configuration. It then calls `gossip/service/gossip_service.go#GossipService.InitializeChannel()`, which starts state synchronization, private data handling and block delivery for the channel. If this peer is responsible for pulling blocks, it connects to the ordering service.
3. `initChannel()` passes information about the chaincodes on the channel to gossip, for use by service discovery. The chaincode definitions were already loaded into the cache when the ledger was opened, and the system chaincodes were deployed when the peer started.

A successful command only means that the channel exists on the peer. The peer still has to pull and [commit the existing blocks](peer_commit.md) before it can endorse normally. Check the current height with `peer channel getinfo -c mychannel`.

#### Recovery After a Restart

The ledger records which channels the peer has joined, so there is no need to join again. When the peer starts, `core/peer/peer.go#Peer.Initialize()` opens every ledger and restores its channel.

### Joining from a Snapshot

Processing a channel from its genesis block takes a long time if it has many blocks. Since v2.3, a peer can join from a snapshot. The snapshot directory must be on the machine where the peer runs:

```bash
peer channel joinbysnapshot --snapshotpath <snapshot directory>
```

This maps to the `JoinChainBySnapshot` operation of `cscc`, which calls `core/peer/peer.go#Peer.CreateChannelFromSnapshot()`. The command returns at once and the peer imports the snapshot in the background. `peer channel joinbysnapshotstatus` shows whether the import is still running, but not its result. When it ends, run `peer channel list` to confirm that the peer has joined. If the import failed, the peer log gives the reason.

This method has some limits:

* **The peer does not have the blocks from before the snapshot** and cannot query earlier history.
* A snapshot does not contain private data in clear text. Other peers must supply it.
* The peer cannot create ledgers for other channels during the import.

The peer checks the hashes of the snapshot files but does not run past transactions again. Therefore, obtain snapshots from a trusted peer and compare the snapshot hashes with other organizations.

### Differences from Earlier Versions

* **v2.5:** The process is largely the same.
* **v1.4:** A peer can only join from the genesis block.

For the full v1.4 analysis, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/channel_join.md).
