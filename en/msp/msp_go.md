## msp.go

> Source version: Fabric 1.4 and earlier

This file defines several core interfaces.

* MSPManager manages MSPs.
* MSP abstracts a service provider and supports operations such as signing and validation.
* Identity supports certificate operations, including retrieving and validating certificate contents.
* SigningIdentity extends Identity with signing capabilities.
