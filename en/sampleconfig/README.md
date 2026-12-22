# sampleconfig

> Source version: Fabric v3.1.5

The `sampleconfig` directory contains sample configuration, which is also used in tests. **Its certificates and private keys are public. Do not use them in production.**

| File | Purpose |
|---|---|
| `sampleconfig/core.yaml` | Configuration of the peer and the `peer` command |
| `sampleconfig/orderer.yaml` | Configuration of the orderer |
| `sampleconfig/configtx.yaml` | Channel configuration, used by `configtxgen` |
| `sampleconfig/msp` | A sample MSP directory |

Programs read their configuration from the directory given by the `FABRIC_CFG_PATH` environment variable. If it is not set, they look in the current directory and then in `/etc/hyperledger/fabric`.

Environment variables override values in the files. Their names consist of a prefix and the path of the setting. For example, `CORE_PEER_LOCALMSPID` corresponds to `peer.localMspId` in `core.yaml`, and `ORDERER_GENERAL_LISTENPORT` to `General.ListenPort` in `orderer.yaml`.

### core.yaml

| Section | Contents |
|---|---|
| `peer` | Listen addresses, TLS, MSP, gossip and the Gateway |
| `vm` | How to connect to Docker |
| `chaincode` | Chaincode builders, timeouts and system chaincodes |
| `ledger` | State database, history database and private data |
| `operations`, `metrics` | Operations interface and metrics |

### orderer.yaml

| Section | Contents |
|---|---|
| `General` | Listen addresses, TLS, MSP and cluster communication |
| `FileLedger` | Where blocks are stored |
| `Admin`, `ChannelParticipation` | The admin interface used by `osnadmin` |
| `Consensus` | Where consensus data is stored |
| `Operations`, `Metrics` | Operations interface and metrics |

### configtx.yaml

`Organizations`, `Capabilities`, `Application`, `Orderer` and `Channel` define reusable settings. `Profiles` combines them into complete channel configurations. To create an application channel, start from `SampleAppChannelEtcdRaft` or `SampleAppChannelSmartBft`.

Once a channel exists, its configuration is stored in the ledger. Changing `configtx.yaml` does not affect existing channels.

For Fabric 1.4 and earlier, see the [appendix](../legacy/README.md).
