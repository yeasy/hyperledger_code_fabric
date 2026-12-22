## pkcs11

> Source version: Fabric 1.4 and earlier

This package implements the BCCSP interface on top of the PKCS #11 standard. A hardware security module (HSM) generates ECDSA keys and performs ECDSA signing and verification. An embedded software BCCSP handles all other operations. When `softwareverify` is true, signature verification is also done in software.
