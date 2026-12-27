# msp

> Source version: Fabric v3.1.5

A Membership Service Provider (MSP) decides whether an identity is valid, which organization it belongs to and what role it has. **An MSP only verifies identities. It does not issue certificates.** An organization usually has one MSP.

### Interfaces

`msp/msp.go` defines the main interfaces:

* `MSP`: the membership rules of one organization. It parses identities (`DeserializeIdentity`), validates them (`Validate`) and checks whether they meet the requirement of a policy (`SatisfiesPrincipal`).
* `MSPManager`: manages the MSPs of all organizations on a channel and selects one by MSP ID.
* `Identity`: an identity, which can verify signatures.
* `SigningIdentity`: the identity of the local node or client, which can sign.

### Implementations

`msp/factory.go#New()` creates an instance according to its type and version:

* **bccsp:** based on X.509 certificates. This is the default type, implemented in `msp/mspimpl.go`.
* **idemix:** based on zero-knowledge proofs, which can hide the identity of a transactor. `msp/idemix.go` wraps an external idemix library.

The channel capabilities determine the version of a channel MSP. With the `V3_0` capability, Ed25519 certificates are supported, but the channel can no longer use MSPs of the idemix type.

### Validating an Identity

`msp/mspimpl.go#bccspmsp.Validate()` checks the following in order:

1. The public key algorithm is supported. ECDSA always is. Ed25519 is supported only by the local MSP and by channel MSPs with `V3_0`.
2. The certificate was issued by a root or intermediate CA of the organization.
3. The certificate is not in the revocation list (CRL).
4. The organizational units (OUs) in the certificate match the configuration.

This method does not check whether the certificate has expired. Callers check that separately, for example with the `ExpirationCheck` filter on the peer.

With NodeOUs enabled, the OU in the certificate determines the role: client, peer, admin or orderer. Certificates listed in `admincerts` still count as administrators.

### Local MSP and Channel MSP

* **The local MSP** resides on the node’s file system. `msp/mgmt/mgmt.go#GetLocalMSP()` returns it. It is used for signing and for checking requests that involve no channel.
* **A channel MSP** is stored in the channel configuration, contains no private key, and is used to verify identities on the channel.

A local MSP directory has the following main contents, read by `msp/configbuilder.go#GetLocalMspConfig()`:

| Directory or file | Contents |
|---|---|
| `cacerts` | Root certificates |
| `intermediatecerts` | Intermediate certificates |
| `signcerts` | The certificate of the node |
| `keystore` | The software provider stores the node’s private signing key here by default. The directory is empty when a hardware security module holds the key |
| `tlscacerts` | TLS root certificates |
| `crls` | Certificate revocation lists |
| `config.yaml` | Settings such as NodeOUs |

For Fabric 1.4 and earlier, see the [appendix](../legacy/README.md).
