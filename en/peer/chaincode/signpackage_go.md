### signpackage.go

> Source version: Fabric 1.4 and earlier

Handles the `peer chaincode signpackage` command by signing an existing chaincode package.

For example,

```bash
$ peer chaincode signpackage <inputpackage> <outputpackage>
```

The command calls signpackage.

It first calls InitCmdFactory to initialize Signer and other structures. This step is similar for all chaincode subcommands, though some initialize different structures.

It then performs the following main steps.

* Reads the file specified by the input argument and calls UnmarshalEnvelopeOrPanic to decode its contents.

* Calls SignExistingPackage to sign the package, then encodes it.
* Writes the encoded contents to the output file.
