### shim

> Source version: Fabric 1.4 and earlier

Chaincode uses the shim package to interact with the peer.

The most important structure is ChaincodeStub. It provides a set of methods for chaincode to call. For example, PutState and GetState write and query key-value pairs.

```text
User chaincode --> ChaincodeStub --> Handler --(ChaincodeMessage)--> Peer
```
