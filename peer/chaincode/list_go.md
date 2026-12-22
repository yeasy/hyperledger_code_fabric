### list.go

> 源码版本：Fabric 1.4 及更早版本

响应 `peer chaincode list` 命令，列出 Peer 上已安装的链码，或通道上已实例化的链码。

例如

```bash
peer chaincode list --installed
peer chaincode list --instantiated -C mychannel
```

`--installed` 和 `--instantiated` 必须且只能指定一个。

处理函数 `getChaincodes()` 先调用 `InitCmdFactory()`，初始化 EndorserClient、Signer 等结构，之后主要过程如下：

* 创建调用 lscc 的提案。查询已安装的链码时，调用 `CreateGetInstalledChaincodesProposal()`；查询已实例化的链码时，调用 `CreateGetChaincodesProposal()`；
* 对提案签名，通过 EndorserClient 发送给 Peer；
* 从应答中解码出 ChaincodeQueryResponse 结构，输出其中的链码信息。
