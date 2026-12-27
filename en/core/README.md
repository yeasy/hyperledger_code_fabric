# core

> Source version: Fabric v3.1.5

The `core` directory implements the main functions of the peer. With about 60,000 lines, it is the largest part of the main repository.

| Package | Function | Details |
|---|---|---|
| `endorser` | Handles transaction proposals | [How a Peer Endorses a Proposal](../process/peer_endorse.md) |
| `chaincode` | Starts chaincode and handles its messages | [Chaincode Execution](../process/peer_callChaincode.md) |
| `chaincode/lifecycle` | Manages chaincode definitions | [Approving and Committing a Chaincode Definition](../process/cc_instantiate.md) |
| `container` | Builds and runs chaincode | [Chaincode Startup](../process/chaincode_start.md) |
| `committer/txvalidator` | Validates the transactions in a block | [How a Peer Commits a Block](../process/peer_commit.md) |
| `ledger` | The ledger | See below |
| `peer` | Manages channel resources | [Joining a Peer to a Channel](../process/channel_join.md) |
| `deliverservice` | Pulls blocks from the ordering service | [How a Peer Commits a Block](../process/peer_commit.md) |
| `scc` | The system chaincodes `cscc` and `qscc` | [Joining a Peer to a Channel](../process/channel_join.md) |
| `aclmgmt` | Access control, which maps resources to policies | See below |
| `handlers` | Replaceable authentication, endorsement and validation plugins | [How a Peer Endorses a Proposal](../process/peer_endorse.md) |
| `transientstore` | Temporarily stores private data produced during endorsement | [How a Peer Commits a Block](../process/peer_commit.md) |

### Ledger

`core/ledger/ledger_interface.go#PeerLedger` defines the ledger interface, and `core/ledger/kvledger/kv_ledger.go#kvLedger` implements it. Each channel has its own ledger, which consists of:

* Block files, which store the blocks this peer has committed
* The state database, which holds the latest value and version of each key in GoLevelDB or CouchDB
* The history database, which records which transactions changed a key, but not the values
* The private data store, which holds the private data that this organization may access

The state and history databases can both be rebuilt from the block files, except for channels joined from a snapshot, which lack the earlier blocks. See [Ledger Storage and Recovery](../process/ledger.md).

### Access Control

`core/aclmgmt` checks permissions by resource name. For example, `peer/Propose` covers submitting a proposal. It looks for an ACL in the channel configuration first and otherwise uses the default policy in `core/aclmgmt/defaultaclprovider.go`. Local administrative operations, such as installing chaincode and joining channels, always use the default policy, whatever the channel configuration says.

For Fabric 1.4 and earlier, see the [appendix](../legacy/README.md).
