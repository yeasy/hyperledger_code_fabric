# Source Tree Overview

> Source version: Fabric v3.1.5

The main Fabric repository contains the peer, the orderer and their tools. Excluding third-party dependencies, tests (including `integration`) and mocks, it has more than 700 Go files and about 140,000 lines.

### Directories

| Directory | Contents |
|---|---|
| [cmd](cmd/README.md) | Entry points of the executables |
| [internal](peer/README.md) | Command-line and tool implementations and the Gateway service, not for external import |
| [core](core/README.md) | Core peer functions: endorsement, validation, ledger and chaincode |
| [orderer](orderer/README.md) | The orderer, including Raft and SmartBFT |
| [common](common/README.md) | Code shared by peers and orderers: channel configuration, policies and block storage |
| [msp](msp/README.md) | Verification of member identities |
| `gossip` | Communication between peers: membership, state synchronization and [private data](process/gossip.md) |
| `discovery` | [Service discovery](process/discovery.md) for peers, channel configuration and endorser combinations |
| [protoutil](protos/README.md) | Helpers that build and parse messages |
| `ccaas_builder` | The builder for external chaincode services |
| `integration` | Integration tests |
| [sampleconfig](sampleconfig/README.md) | Sample configuration |
| [images](images/README.md) | Build files for the Docker images |
| [docs](docs/README.md) | Source of the official documentation |
| [scripts](scripts/README.md) | Build, check and installation scripts |

The `vendor` directory holds third-party dependencies. You can ignore it when reading the code.

### Related Repositories

Some code has moved out of the main repository, and related components have repositories of their own:

| Repository | Contents |
|---|---|
| [fabric-protos](https://github.com/hyperledger/fabric-protos) | Message and service definitions, formerly `protos` |
| [fabric-lib-go](https://github.com/hyperledger/fabric-lib-go) | Cryptography, logging and metrics, formerly `bccsp` and others |
| [fabric-chaincode-go](https://github.com/hyperledger/fabric-chaincode-go) | The Go chaincode interface, formerly the `shim` package |
| [fabric-contract-api-go](https://github.com/hyperledger/fabric-contract-api-go) | The Go contract programming interface |
| [fabric-gateway](https://github.com/hyperledger/fabric-gateway) | Client libraries for applications |
| [fabric-ca](https://github.com/hyperledger/fabric-ca) | The certificate authority |
| [fabric-samples](https://github.com/hyperledger/fabric-samples) | A test network, sample chaincode and applications |

### Reading Order

1. Start with the [core workflows](process/README.md) and follow a transaction to see how the parts work together. The programs start in `cmd/peer/main.go` and `cmd/orderer/main.go`.
2. Look up the package chapters as needed, and continue from the entry points they list.
3. Read the tests in `integration` to see how features are used in practice.
