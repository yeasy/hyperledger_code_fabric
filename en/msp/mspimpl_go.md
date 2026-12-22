## mspimpl.go

> Source version: Fabric 1.4 and earlier

The bccspmsp struct is the default implementation of the MSP interface. Calling `msp.New()` with BCCSPNewOpts creates an instance of it. The BCCSP returned by `factory.GetDefault()` performs its cryptographic operations, so the algorithms depend on the configuration.

The main methods are:

* Setup() initializes the MSP with the supplied configuration.
* GetType() returns the type, `FABRIC` (0).
* GetIdentifier() returns the name of the MSP.
* GetDefaultSigningIdentity() returns the default signing identity for this MSP.
* GetSigningIdentity() is not implemented and always returns an error.
* Validate() validates the supplied Identity object.
* DeserializeIdentity() reconstructs an Identity object from its serialized form.
* SatisfiesPrincipal() checks whether an Identity matches the specified principal (MSPPrincipal).
* getIdentityFromConf() parses a PEM-encoded X.509 certificate from the MSP configuration and creates an Identity object.
* getSigningIdentityFromConf() does the same and also obtains the corresponding private key to create an Identity object that can sign messages. It looks for the key in the BCCSP keystore first and imports it from the configuration if it is not found there.
