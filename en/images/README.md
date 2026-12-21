# images

> Source version: Fabric 1.4 and earlier, update pending

This directory contains configuration files and scripts for building Docker images. Most are Dockerfile.in files that serve as templates for generating a Dockerfile for each image.

The directory contains Dockerfile templates and build scripts for the following images:

* ccenv provides the base environment for running Go chaincode. It includes chaintool, protoc-gen-go, and the goshim package.
* javaenv provides the base environment for running Java chaincode. It includes javashim, protos, Maven, and a Java environment, among other components.
* kafka is the Kafka image.
* order is the fabric-orderer image. It includes the orderer binary, the orderer.yaml configuration file, and the msp-sampleconfig package, among other components.
* peer is the fabric-peer image. It includes the peer binary, the core.yaml configuration file, and the msp-sampleconfig and genesis-sampleconfig packages, among other components.
* tetenv is the test environment image. It includes binaries and configuration files for gotools, peer, orderer, and other components, along with msp-sampleconfig and softhsm2.
* zookeeper is the ZooKeeper image.
