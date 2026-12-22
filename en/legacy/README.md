# Source Notes for Fabric 1.4 and Earlier

> Source version: Fabric 1.4 and earlier

This part collects older notes organized by package and file. They are only for reference on past implementations.

Since 2.0, Fabric has reorganized its directories several times, and many files have been moved, renamed or deleted. To read the current source code, start with the [source tree overview](../overview.md) and the [core workflows](../process/README.md). The complete 1.4 edition is on the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/tree/v1.4/en).

The most common directories have moved as follows:

| Location in 1.4 | Location in v3.1.5 |
|---|---|
| `bccsp` | `bccsp` in the `fabric-lib-go` repository |
| `common/flogging`, `common/metrics` | `common` in the `fabric-lib-go` repository |
| `common/localmsp` | Removed. The `msp` package provides signing identities directly |
| `common/tools` | `internal` and `cmd`. `protolator` moved to the `fabric-config` repository, and `idemixgen` to the `IBM/idemix` repository |
| `core/chaincode/shim` | The `fabric-chaincode-go` repository |
| `core/comm` | `internal/pkg/comm` |
| `examples` | Removed. Samples are in the `fabric-samples` repository |
| `idemix` | The `IBM/idemix` repository |
| `orderer/consensus/kafka`, `orderer/consensus/solo`, `token` | Removed |
| `peer` | `internal/peer` and `cmd/peer` |
| `protos` | The `fabric-protos` repository, with generated Go code in `fabric-protos-go-apiv2`. Helper functions are in `protoutil` |
