### mcs.go

> Source version: Fabric 1.4 and earlier

MSPMessageCryptoService implements the MessageCryptoService interface. It validates identities and signs and verifies gossip messages. It does not encrypt anything.

#### NewMCS

Creates an MSPMessageCryptoService instance. The function takes three parameters.

* policies.ChannelPolicyManagerGetter returns the policy manager of a given channel.
* crypto.LocalSigner signs with the local identity.
* mgmt.DeserializersManager manages the identity deserializers.

#### ValidateIdentity

Validates a remote peer's identity. Returns an error if the identity is invalid, revoked, or expired.

#### GetPKIidOfCert

Returns the PKI-ID of a peer identity, or nil on error. It only computes a hash and does not check whether the identity is valid.

* Deserializes peerIdentity to get the MSP ID and the identity contents (IdBytes).
* Concatenates the two and returns their SHA-256 hash.

#### VerifyBlock

Verifies the signatures and contents of a block. Returns an error if any check fails.

* The byte array can be deserialized into a common.Block structure.
* The number in the block header matches the supplied seqNum.
* The block's channel matches the supplied chainID.
* The block has metadata, and the signatures can be read from it.
* Header.DataHash equals the hash of block.Data.
* The signatures in the metadata satisfy the channel's BlockValidation policy.

#### Sign

Signs a message with the local identity.

#### Verify

Verifies a message signature against the public key of peerIdentity.

* Calls `getValidatedIdentity()` to obtain identity and chainID.
* If chainID is empty, peerIdentity belongs to the local MSP, so it calls `identity.Verify()` directly.
* Otherwise, it calls `VerifyByChannel()`, and the signature must satisfy the read policy of that channel.

#### VerifyByChannel

Evaluates the message and signature against the application read policy (`/Channel/Application/Readers`) of the channel identified by chainID.

#### Expiration

Returns the expiration time of peerIdentity.

#### getValidatedIdentity

Validates peerIdentity and returns the MSP identity and the matching chainID.

* It deserializes peerIdentity into a SerializedIdentity structure.
* It tries the local MSP's deserializer. If that succeeds, the identity is well formed, and its MSP ID is the local one, the function returns the identity, an empty chainID, and the result of `Validate()`.
* Otherwise, it tries the deserializer of each channel in turn, validates the result, and returns the first identity that passes together with its chainID. It returns an error if none passes.

If the identity is not well formed, the function returns an error at once and does not try other channels.
