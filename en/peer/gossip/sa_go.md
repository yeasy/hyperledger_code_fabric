### sa.go

> Source version: Fabric 1.4 and earlier

mspSecurityAdvisor implements the SecurityAdvisor interface on top of the MSP.

#### NewSecurityAdvisor

Creates an mspSecurityAdvisor instance.

#### OrgByPeerIdentity

Returns the identifier (OrgIdentityType) of the organization that peerIdentity belongs to, which is its MSP ID.

* It first tries the local MSP's deserializer and returns the MSP ID if that succeeds.
* Otherwise, it tries the deserializer of each channel in turn and returns the MSP ID from the first one that succeeds.
* It returns nil if all of them fail.

This method does not check whether the identity is valid. Callers must do that themselves.
