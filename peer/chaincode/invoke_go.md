### invoke.go

> 源码版本：Fabric 1.4 及更早版本

响应 `peer chaincode invoke` 命令，调用链码并提交交易。

例如

```bash
peer chaincode invoke -C mychannel -n test_cc -c '{"Args":["invoke","a","b","10"]}' -o orderer0:7050
```

处理函数 `chaincodeInvoke()` 先调用 `InitCmdFactory()`，初始化 EndorserClient、Signer、BroadcastClient 等结构，再调用 `chaincodeInvokeOrQuery()`，具体过程见 [common.go](common_go.md)。

* 背书策略需要多个组织背书时，用多个 `--peerAddresses` 参数指定这些组织的 Peer。
* 命令将交易发送给 orderer 后就返回，此时交易还没有提交到账本，也可能在验证时被判为无效。指定 `--waitForEvent` 时，会等待交易提交后再返回。
