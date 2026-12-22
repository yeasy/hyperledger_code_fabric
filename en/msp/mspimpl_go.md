## mspimpl.go

> Source version: Fabric 1.4 and earlier

The bccspmsp struct implements the MSP interface. NewBccspMsp() creates an instance of this struct.

bccspmsp provides a default MSP implementation with the following settings:

* Type is `FABRIC = 0`.
* bccsp uses SHA-2 256.


The main methods are:

* Setup() initializes the MSP with the supplied configuration.
* GetType() returns the type, currently `FABRIC` (0).
* GetIdentifier() returns the name of the MSP.
* GetDefaultSigningIdentity() retrieves the default signing identity for this MSP.
* GetSigningIdentity() retrieves a signing identity from this MSP.
* Validate() validates the supplied Identity object.
* DeserializeIdentity() reconstructs an Identity object from its serialized form.
* SatisfiesPrincipal() checks whether an Identity satisfies the specified policy.

* getIdentityFromConf() parses X.509 certificate information, including the public key, from the local configuration file and uses it to create an Identity object.
* getSigningIdentityFromConf() parses X.509 certificate information, including the public key, from the local configuration file and uses it to create an Identity object that can sign messages.
