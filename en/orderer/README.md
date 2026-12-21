# orderer

> Source version: Fabric 1.4 and earlier, update pending

The Fabric 1.x architecture separates consensus into a dedicated fabric-orderer module that performs ordering. Its primary responsibilities are handling broadcast requests from clients and implementing the deliver interface through which the orderer sends blocks to peers. The orderer must also maintain multiple channels.

The orderer module currently supports three ordering types:

* Solo provides single-node ordering for experimental use. It offers neither scalability nor fault tolerance.
* Kafka uses a Kafka cluster for ordering and supports persistence and scalability.
* BFT provides Byzantine fault tolerance. The implementation is incomplete.

Two ledger storage types are available:

* Ram keeps a configurable number of recent blocks in memory (1,000 by default).
* File stores block records in the file system. By default, it uses the `hyperledger-fabric-ordererledger` file in the temporary directory.

The [sampleconfig](../sampleconfig/README.md) directory contains a sample configuration file, `orderer.yaml`.
