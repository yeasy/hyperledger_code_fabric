# protos

> Source version: Fabric v3.1.5

Fabric defines its messages and gRPC services with Protocol Buffers. **The public interface definitions have moved out of the main repository.**

| Location | Contents |
|---|---|
| [fabric-protos](https://github.com/hyperledger/fabric-protos) | The proto source files |
| [fabric-protos-go-apiv2](https://github.com/hyperledger/fabric-protos-go-apiv2) | Generated Go code, used by v3.x |
| [fabric-protos-go](https://github.com/hyperledger/fabric-protos-go) | Generated Go code with the older API, used by v2.5 |
| The `protoutil` package in the main repository | Helpers that build and parse messages, formerly `protos/utils` |

Messages used only internally are still in the main repository, such as `common/ledger/blkstorage/storage.proto`. `make protos` generates their code.

### Main Messages

| Package | Message | Purpose |
|---|---|---|
| `common` | `Envelope`, `Block` | A signed message, a block |
| `common` | `ConfigUpdate` | A channel config update |
| `peer` | `SignedProposal`, `ProposalResponse` | A transaction proposal and its endorsement |
| `peer` | `Transaction` | An endorsed transaction |
| `peer` | `ChaincodeMessage` | A message between the peer and chaincode |
| `ledger/rwset` | `TxReadWriteSet` | A read-write set |
| `orderer` | `BroadcastResponse`, `DeliverResponse` | Responses of the ordering service |

A transaction is nested in layers. `Envelope` contains a signature and a `Payload`. `Payload` contains the channel header, the signature header and a `Transaction`. `Transaction` contains the chaincode proposal, the result and the endorsements. Each layer is stored as bytes and has to be parsed in turn.

### protoutil

Commonly used functions include:

* `protoutil/proputils.go#CreateChaincodeProposal()` creates a transaction proposal.
* `protoutil/txutils.go#CreateSignedTx()` checks that the endorsed results match, then assembles and signs a transaction.
* `protoutil/proputils.go#ComputeTxID()` computes the transaction ID from the nonce and the creator.
* `protoutil/blockutils.go#BlockHeaderHash()` encodes a block header in ASN.1 and computes its hash.

Protocol Buffers does not guarantee that a message always encodes to the same bytes. Signatures and hashes therefore cover bytes that have already been encoded. Do not encode a message again to compute them.

For Fabric 1.4 and earlier, see the [appendix](../legacy/README.md).
