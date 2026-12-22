## msp.go

> Source version: Fabric 1.4 and earlier

This file defines the core interfaces for Membership Service Providers (MSPs):

* MSPManager manages multiple MSPs.
* MSP abstracts a membership service provider. It deserializes and validates identities, checks whether an identity matches a given principal, and retrieves signing identities.
* Identity represents an identity and supports operations such as validating its certificate, verifying signatures, and serialization.
* SigningIdentity extends Identity with signing capabilities.
