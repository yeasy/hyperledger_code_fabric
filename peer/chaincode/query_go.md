### query.go

> 源码版本：Fabric 1.4 及更早版本

响应 `peer chaincode query` 命令，调用链码并输出返回结果。

例如

```bash
peer chaincode query -C mychannel -n test_cc -c '{"Args":["query","a"]}'
```

处理函数 `chaincodeQuery()` 先调用 `InitCmdFactory()`，初始化 EndorserClient、Signer 等结构，再调用 `chaincodeInvokeOrQuery()`，具体过程见 [common.go](common_go.md)。

与 invoke 不同，query 不创建交易，也不连接 orderer，只输出一个 Peer 返回的结果。即使链码中有写操作，也不会修改账本。
