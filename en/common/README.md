# common

> Source version: Fabric v3.1.5

The `common` directory contains code shared by peers and orderers. Channel configuration and policies are at its center.

### Channel Configuration

* **`channelconfig`** parses the channel configuration. `common/channelconfig/bundle.go#NewBundle()` turns it into ready-to-use resources: the policy manager, the MSP manager, and the application and orderer settings. After a config update, a new `Bundle` replaces the old one as a whole.
* **`configtx`** validates config updates. `common/configtx/validator.go#ValidatorImpl.ProposeConfigUpdate()` finds the changed items, checks that each one satisfies its modification policy (`mod_policy`), and produces the new configuration.
* **`capabilities`** defines channel capabilities. A node that does not support a required capability stops, so that its results cannot differ from those of other nodes.

### Policies

* **`policies`** manages policies in a tree that follows the levels of the channel configuration, such as `/Channel/Application/Writers`. An implicit meta policy combines the policies with a given name one level down, as in `MAJORITY Admins`.
* **`cauthdsl`** implements signature policies, which are evaluated against the identities of the signers.
* **`policydsl`** parses policy expressions such as `AND('Org1MSP.member','Org2MSP.member')`.

`common/policies/policy.go#PolicyLogger.EvaluateSignedData()` is a common entry point for checking signatures.

For the full process, see [Channel Configuration Updates and Policies](../process/config_update.md).

### Blocks

* **`ledger/blkstorage`** appends blocks to files and indexes them. `common/ledger/blkstorage/blockstore.go#BlockStore` provides the read and write interface. Both peers and orderers use it.
* **`deliver`** delivers blocks. `common/deliver/deliver.go#Handler.Handle()` handles client requests. See [Handling Deliver Calls](../process/orderer_deliver.md).
* **`deliverclient`** is the client that pulls blocks from orderers. Both peers and orderers use it. See [How a Peer Commits a Block](../process/peer_commit.md).

### Other Packages

`common/crypto` checks certificate expiration and generates random numbers. `common/fabhttp` provides the HTTP server for the operations interface. `common/viperutil` reads configuration files.

Logging (flogging) and metrics have moved to `fabric-lib-go`. `configtxgen`, `configtxlator` and `cryptogen`, which used to be in `common`, have moved to [`internal`](../cmd/README.md).

For Fabric 1.4 and earlier, see the [appendix](../legacy/README.md).
