### signpackage.go

> Source version: Fabric 1.4 and earlier

Handles the `peer chaincode signpackage` command, which adds a signature to an existing chaincode package file. The input file must have been created with `peer chaincode package -s`.

For example,

```bash
peer chaincode signpackage <inputpackage> <outputpackage>
```

The handler, `signpackage()`, calls `InitCmdFactory()` to initialize Signer and other structures. The main steps that follow are listed below.

* It reads the input file and decodes it into an Envelope structure with `UnmarshalEnvelopeOrPanic()`.
* It calls `SignExistingPackage()` to append a signature by the local identity.
* It encodes the result and writes it to the output file.
