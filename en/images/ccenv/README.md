## ccenv

> Source version: Fabric 1.4 and earlier

Defines the fabric-ccenv image, the build environment used to compile Go chaincode and install the dependencies of Node.js chaincode.

The Dockerfile.in file contains the following:

```dockerfile
FROM _BASE_NS_/fabric-baseimage:_BASE_TAG_
RUN npm install -g npm@latest-6
COPY payload/chaintool payload/protoc-gen-go /usr/local/bin/
ADD payload/goshim.tar.bz2 $GOPATH/src/
RUN mkdir -p /chaincode/input /chaincode/output
```
