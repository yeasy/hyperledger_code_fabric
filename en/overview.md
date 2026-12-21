# Overall Structure

> Source version: Fabric 1.x, code size measured on v2.5.2, update pending

Starting with version 1.0.0, Hyperledger Fabric decoupled its architecture into three main components:

* fabric-peer: Acts as a peer and supports two roles, endorser and committer.
* fabric-ca: Formerly membersrvc, now a separate project.
* fabric-order: Acts as an orderer.

In the 1.x releases discussed here, the Fabric project contains the code for both peers and orderers.

## Core Code

The fabric project consists primarily of code, tools, and scripts. As of v2.5.2, the core source code spans 797 files and 157K lines.

```sh
$ cd fabric
$ find bccsp ccaas_builder cmd common core discovery gossip internal msp orderer pkg protoutil tools \
    -not -path "*/vendor/*" \
    -not -path "*mock*" \
    -name "*.go"  \
    -not -name "*_test.go" \
    -not -name "test_*.go" \
    | wc -l

     797
$ find bccsp ccaas_builder cmd common core discovery gossip internal msp orderer pkg protoutil tools \
    -not -path "*/vendor/*" \
    -not -path "*mock*" \
    -name "*.go"  \
    -not -name "*_test.go" \
    -not -name "test_*.go" \
    | xargs cat | wc -l

156982
```

### Source Code

The following packages implement Fabric's core functionality:

* [bccsp](bccsp/README.md): Supports cryptographic algorithms and mechanisms for encryption and decryption.
* [common](common/README.md): Contains common modules.
* [core](core/README.md): Contains most of the core implementation. Other packages provide higher-level interfaces that ultimately call code in this package.
* `events`: Supports the event framework.
* [examples](examples/README.md): Contains sample chaincode.
* `gossip`: Implements the gossip protocol.
* [msp](msp/README.md): Implements the Membership Service Provider.
* [orderer](orderer/README.md): Contains the entry points and framework code for the ordering service.
* [peer](peer/README.md): Contains the entry points and framework code for the peer.
* [protos](protos/README.md): Contains protobuf definitions for various protocols and messages, along with the generated Go files.

### Source Code Tools

The following packages support development:

* [bddtests](https://github.com/hyperledger/fabric/tree/v1.0.0/bddtests): A test package containing many behavior-driven development (BDD) test cases.
* [gotools](gotools/README.md): Installs Go development tools.
* [vendor](https://github.com/hyperledger/fabric/tree/v1.0.0/vendor): Manages dependencies.

### Installation and Deployment

These directories support installation and deployment:

* [busybox](https://github.com/hyperledger/fabric/tree/c9242fe6a15224d97ab91d46cd3a8b8393dd3bd8/busybox): A BusyBox environment that provides a minimal Linux system.
* [devenv](https://github.com/hyperledger/fabric/tree/v1.0.0/devenv): Sets up the development environment.
* [images](images/README.md): Contains templates and other resources for building images.
* [scripts](scripts/README.md): Contains various installation and configuration scripts.

### Other Tools

Other tools include:

* [docs](docs/README.md): Contains the documentation, most of which is [available online](http://hyperledger-fabric.readthedocs.io).


## Configuration, Scripts, and Documentation

In addition to these directories, the project includes documentation, installation requirements, license information, and other files.

### Docker Files

* .baseimage-release: Specifies the version number to use when building baseimage.
* .dockerignore: Lists directories to exclude from Docker image builds, including .git.

### Git Files

* .gitattributes: Defines Git attributes, including line-ending rules for different file types. All files default to Linux line endings (`\n`).
* .gitignore: Lists files and directories that Git ignores, including intermediate build directories such as build and bin.
* .gitreview: Configures git review and specifies the project repository address.
* README.md: Describes the project and provides useful links.

### Travis Files

* .travis.yml: Configures Travis to build with Go 1.6 and run three test suites: unit-test, behave, and node-sdk-unit-tests.

### Other Files

* LICENSE: Contains the Apache 2 license.
* docker-env.mk: Defines environment variables for Docker image builds. The Makefile includes this file.
* Makefile: Runs tests, checks formatting, installs dependencies, builds images, and performs other tasks.
* mkdocs.yml: Configures the documentation build for http://hyperledger-fabric.readthedocs.io.
* TravisCI_Readme.md
