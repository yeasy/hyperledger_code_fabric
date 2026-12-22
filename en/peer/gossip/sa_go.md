### sa.go

> Source version: Fabric 1.4 and earlier

mspSecurityAdvisor implements the SecurityAdvisor interface using the peer's MSP.

#### NewSecurityAdvisor

Creates an mspSecurityAdvisor instance.

#### OrgByPeerIdentity

Returns the identity of the organization that peerIdentity belongs to as an OrgIdentityType.

* First, checks peerIdentity against the local MSP. Calls GetLocalDeserializer to obtain the local deserializer and uses it to deserialize peerIdentity. If no error occurs, the local MSP has successfully deserialized the identity. Calls GetMSPIdentifier and returns the result as an OrgIdentityType.

* If the local check fails, calls GetChannelDeserializers to obtain each chainID and its corresponding IdentityDeserializer. Uses each deserializer to deserialize peerIdentity. If deserialization succeeds, calls GetMSPIdentifier and returns the result as an OrgIdentityType.
