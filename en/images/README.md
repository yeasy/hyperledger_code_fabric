# images

> Source version: Fabric v3.1.5

The `images` directory contains the Dockerfiles of the images. `make docker` builds these images:

| Image | Purpose |
|---|---|
| `fabric-peer` | The peer node, with `ccaas_builder` included |
| `fabric-orderer` | The orderer node |
| `fabric-ccenv` | Compiles Go chaincode |
| `fabric-baseos` | Runs Go chaincode |

`fabric-peer` and `fabric-orderer` use multi-stage builds: they compile the program and copy it to an image that contains only the runtime. Configuration files are in `/etc/hyperledger/fabric` and data is in `/var/hyperledger`.

The `fabric-javaenv` and `fabric-nodeenv` images for Java and Node.js chaincode are built in the [fabric-chaincode-java](https://github.com/hyperledger/fabric-chaincode-java) and [fabric-chaincode-node](https://github.com/hyperledger/fabric-chaincode-node) repositories.

Since v3.0, the `fabric-tools` image is no longer published. Use the command-line programs in the release package instead. The `images/tools` directory still exists, but `make docker` does not build it.

For Fabric 1.4 and earlier, see the [appendix](../legacy/README.md).
