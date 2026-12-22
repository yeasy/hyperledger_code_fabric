## Gossip and Private Data Distribution

> Source version: Fabric v3.1.5

Peers communicate through gossip to discover members, distribute private data and synchronize blocks. **In the v3.x sample configuration, each peer pulls blocks directly from the ordering service, and gossip is mainly used for membership and private data.** Gossip must still be configured correctly if you use private data or service discovery.

### Connecting

A peer learns about others in two ways:

* **Peers in its own organization:** At startup, it connects to the addresses in `peer.gossip.bootstrap`. They must belong to the same organization, or the connection is refused.
* **Peers in other organizations:** After joining a channel, `gossip/gossip/gossip_impl.go#Node.learnAnchorPeers()` connects to the anchor peers in the channel configuration.

When two peers connect, `gossip/comm/comm_impl.go#commImpl.authenticateRemotePeer()` exchanges and verifies identities. It checks the other peer's certificate and signature, and confirms that the TLS certificate hash in the message matches the connection, so that an identity cannot be reused by someone else.

### Membership

`gossip/discovery/discovery_impl.go#gossipDiscoveryImpl` maintains the list of members:

* `periodicalSendAlive()` sends signed heartbeats, every 5 seconds by default.
* `periodicalCheckAlive()` marks a peer as offline after 25 seconds without a heartbeat.
* `periodicalReconnectToDead()` tries to reconnect to offline peers.

Peers also publish their state on each channel, including the ledger height and the installed chaincodes. Service discovery uses this information to choose endorsing peers.

#### Communication Between Organizations

`peer.gossip.externalEndpoint` is the address published to other organizations. **If it is not set, other organizations do not know about the peer.** They cannot request private data from it, and it does not appear in service discovery results.

Each organization also needs at least one reachable anchor peer. `Node.disclosurePolicy()` controls which membership information is forwarded. Another organization only receives information about members of the sender's organization and its own, not about third parties, and internal addresses are removed.

### Distributing Private Data

A private data collection defines which organizations may store the data. The data is not part of the transaction. It travels directly between member peers.

![How private data is distributed](_images/private_data.svg)

#### Push During Endorsement

After running a transaction, the endorsing peer calls `gossip/service/gossip_service.go#GossipService.DistributePrivateData()` to push the data to other peers and then saves it in the local transient store. Two parameters of the collection control how many peers receive it:

* `requiredPeerCount`: At least this many peers must acknowledge the data, or the endorsement fails.
* `maxPeerCount`: The data is pushed to at most this many peers.

`gossip/privdata/distributor.go#distributorImpl.disseminationPlanForMsg()` chooses the peers. It first picks one at random from each eligible organization. If the limit is not reached, it picks more at random from the rest.

If `requiredPeerCount` is 0, the push may fail unnoticed. If the endorsing peer then fails before the commit, **the data may be lost forever**, with only the hash left on the chain. Use at least 1 in production.

#### Fetch at Commit

Before a peer commits a block, `gossip/privdata/pvtdataprovider.go#PvtdataProvider.RetrievePvtdata()` collects the data that the peer may store. For the search order, see [How a Peer Commits a Block](peer_commit.md).

`gossip/privdata/pull.go#puller` handles requests to other peers:

* The requester chooses peers by the collection policy and skips those where the data is about to expire.
* On the responder, `filterNotEligible()` checks that the requester is a member of the collection and returns nothing if it is not.
* The requester hashes the data and compares the result with the hash in the block. Data that does not match is not used and is left for reconciliation.

Forged data from another peer therefore fails the check.

#### Reconciliation

`gossip/privdata/reconcile.go#Reconciler` regularly gets the list of missing data from the ledger, requests it from other members, checks the hashes, and writes it to the private data store and the state database. By default, it runs every minute and handles up to 10 blocks per batch, newest first.

Data that could not be fetched moves to a low-priority list, which is retried every 60 minutes by default.

The same mechanism covers these cases:

* An organization that joins a collection gets earlier private data.
* A peer that joins a channel from a snapshot gets the data for which the snapshot has only hashes.

### Synchronizing Blocks

Two features are off in the sample configuration:

| Setting | Function |
|---|---|
| `peer.deliveryclient.blockGossipEnabled` | Forward new blocks to other peers in the organization |
| `peer.gossip.state.enabled` | Fetch blocks in batches from other peers on the channel when behind |

`gossip/state/state.go#GossipStateProviderImpl.antiEntropy()` implements state transfer. It regularly compares the ledger height with that of other peers. If the peer is behind, `requestBlocksInRange()` requests the missing blocks in batches.

Two parameters decide which peers pull blocks from the ordering service. **They cannot both be true, or the peer crashes:**

* `peer.gossip.orgLeader`: This peer always pulls blocks from the ordering service. The default is true.
* `peer.gossip.useLeaderElection`: The peers of the organization elect a leader to pull blocks. The default is false.

If only some peers connect to the ordering service, enable the features above. Otherwise the other peers receive no blocks. Forwarding covers new blocks and state transfer covers missed ones, so both are normally needed.

### Troubleshooting

| Symptom | What to check |
|---|---|
| Peers of other organizations are not visible | Anchor peers, `externalEndpoint` and network access |
| Endorsement reports too few eligible peers | The `requiredPeerCount` of the collection, and whether member peers are online |
| Commits are slow and the log reports missing private data | Connections between member peers, and whether `maxPeerCount` is too small |
| A peer no longer receives new blocks | The combination of `orgLeader`, `useLeaderElection` and `blockGossipEnabled` |

### Differences from Earlier Versions

* **v2.5:** Private data is distributed in essentially the same way. In the sample configuration, `blockGossipEnabled` is true, so peers forward blocks.
* **v1.4:** The sample configuration uses leader election, and the leader forwards blocks to the other peers. Reconciliation was introduced in v1.4, without the low-priority list.
