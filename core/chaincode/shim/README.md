### shim

> 源码版本：Fabric 1.4 及更早版本

链码使用 shim 包与 Peer 交互。

其中最重要的是 ChaincodeStub 结构，它提供了一系列供链码调用的方法，例如用 PutState 和 GetState 写入和查询键值对。

```text
用户链码 --> ChaincodeStub --> Handler --(ChaincodeMessage)--> Peer
```
