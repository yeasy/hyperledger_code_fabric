### mcs.go

> Source version: Fabric 1.4 and earlier

mspMessageCryptoService provides cryptographic services for gossip messages and implements the MessageCryptoService interface.

#### NewMCS

Creates an mspMessageCryptoService instance. The function takes three parameters.

* policies.ChannelPolicyManagerGetter provides access to the policy manager for a given channel through a getter method.

* crypto.LocalSigner provides an instance of the signer.

* mgmt.DeserializersManager manages deserializers.

#### ValidateIdentity

Validates a remote peer's identity. Returns an error if the identity is invalid, revoked, or expired. Otherwise, it returns nil.

#### GetPKIidOfCert

Returns the PKI-ID of the peer identity, or nil on error. The peer's PKI-ID is a SHA2-256 hash derived from peerIdentity, the serialized representation of the MSP identity.

* Deserializes peerIdentity.
* Concatenates the deserialized msp-id and idbytes to form the raw byte array.
* Calls Hash to compute and return the SHA2-256 hash of raw.

#### VerifyBlock

Verifies that the block is signed and that the sequence number in the block header matches the supplied sequence number. Returns nil if all checks pass or an error otherwise.

* Converts the supplied signedBlock byte array to a common.block structure.
* Compares the sequence number in the block header with the supplied sequence number.
* Extracts channelid and compares it with the supplied channelID.
* Verifies that Header.DataHash equals the hash of block.Data.
* Retrieves the signature verification policy and uses it to verify the signature against the block data.

#### Sign

Signs a sequence of bytes.

#### Verify

Checks whether the signature is valid for the message under the peer's verification key.

* Calls getValidatedIdentity to obtain identity and chainID.
* If chainID is empty, peerIdentity belongs to the peer's local MSP. Calls identity.Verify to verify the signature directly.
* If chainID is nonempty, the signature must satisfy the read policy of the channel identified by chainID. Calls VerifyByChannel to verify it.

#### VerifyByChannel

* Retrieves the policy manager for chainID.
* Gets the channel's read policy from the policy manager.
* Uses the read policy to evaluate the message and its signature.

#### Expiration

Returns the expiration time of peerIdentity.

#### getValidatedIdentity

Retrieves the MSP identity and chainID from peerIdentity.

* Assumes that peerIdentity is a serialized Identity. First, it deserializes peerIdentity using the deserializer instance.
* Checks the identity against the local MSP. Calls GetLocalDeserializer to obtain the local deserializer and uses it to deserialize peerIdentity. If no error occurs, the local MSP has successfully deserialized the identity. The function then checks the other attributes and the MSP identifier. If these checks pass, peerIdentity belongs to the peer's local MSP, and the function returns identity and an empty chainID.
* If local validation fails, calls GetChannelDeserializers to obtain each chainID and its corresponding IdentityDeserializer. Uses each deserializer to deserialize peerIdentity and checks whether the resulting identity is valid. Returns the identity and chainID if validation succeeds, or an error if all attempts fail.
