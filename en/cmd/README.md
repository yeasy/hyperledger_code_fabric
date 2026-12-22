# cmd

> Source version: Fabric v3.1.5

The `cmd` directory contains the entry points of the executables, one per subdirectory except `common`. An entry point mainly parses the command line. Most implementations are in the `internal` directory, but the generation flow of `cryptogen` is in `cmd/cryptogen/main.go`.

| Program | Purpose | Implementation |
|---|---|---|
| `peer` | The peer node and its management commands | [`internal/peer`](../peer/README.md) |
| `orderer` | The orderer node | [`orderer/common/server`](../orderer/README.md) |
| `osnadmin` | Manages the channels of an orderer | `internal/osnadmin` |
| `configtxgen` | Generates the genesis block of a channel | `internal/configtxgen` |
| `configtxlator` | Converts configuration formats and computes config updates | `internal/configtxlator` |
| `cryptogen` | Generates certificates and keys for testing | `cmd/cryptogen`, `internal/cryptogen` |
| `discover` | Queries service discovery | `discovery/cmd` |
| `ledgerutil` | Compares snapshots and checks ledgers | `internal/ledgerutil` |

### Common Tools

* **`configtxgen`** reads a profile from `configtx.yaml` and writes a genesis block. See [Creating a Channel](../process/channel_create.md).
* **`configtxlator`** helps update a channel configuration. Convert the configuration to JSON with `proto_decode`, edit it, convert it back with `proto_encode`, and compute the difference with `compute_update`.
* **`cryptogen`** is only suitable for testing. In production, use Fabric CA or another certificate authority.
* **`ledgerutil`** helps investigate differences between peers. `compare` compares two snapshots, `identifytxs` finds transactions that may have caused a difference, and `verify` checks the integrity of a ledger.

For Fabric 1.4 and earlier, see the [appendix](../legacy/README.md).
