# bccsp

> Source version: Fabric v3.1.5

The Blockchain Crypto Service Provider (BCCSP) wraps hashing, signing, verification and encryption. **This package has moved to the [fabric-lib-go](https://github.com/hyperledger/fabric-lib-go) repository.** The main repository imports it as `github.com/hyperledger/fabric-lib-go/bccsp`.

### Interface

The `BCCSP` interface has three groups of methods:

* Keys: `KeyGen`, `KeyDeriv`, `KeyImport` and `GetKey`
* Hashes: `Hash` and `GetHash`
* Signatures and encryption: `Sign`, `Verify`, `Encrypt` and `Decrypt`

The `Key` interface represents a key, which is looked up by its subject key identifier (SKI). Option parameters select the algorithm.

### Implementations

| Implementation | Description |
|---|---|
| `sw` | Software only, with keys stored in files. This is the default |
| `pkcs11` | Uses a hardware security module (HSM) through PKCS #11. Private keys never leave the hardware |

To use `pkcs11`, compile the peer and orderer yourself with `GO_TAGS=pkcs11`.

Since v3.0, `sw` supports Ed25519 signatures. Ed25519 certificates can be used only after the channel enables the `V3_0` capability.

### Initialization

`InitFactories` in the `factory` subpackage creates the instance from the configuration and runs only once. The peer settings are in `peer.BCCSP` of `core.yaml`, read by `internal/peer/common/common.go#InitCrypto()`. The orderer settings are in `General.BCCSP` of `orderer.yaml`.

The main user of BCCSP is the [MSP](../msp/README.md).

For Fabric 1.4 and earlier, see the [appendix](../legacy/README.md).
