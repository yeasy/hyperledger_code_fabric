### upgrade.go

> 源码版本：Fabric 1.4 及更早版本

响应 `peer chaincode upgrade` 命令，将通道上已实例化的链码升级到新版本。新版本的链码需要先安装到 Peer。

例如

```bash
peer chaincode upgrade -C mychannel -n test_cc -o orderer0:7050 -c '{"Args":["init","a","100","b","200"]}' -v 1.1
```

处理函数 `chaincodeUpgrade()` 先调用 `InitCmdFactory()` 进行初始化，再调用 `upgrade()`，最后把返回的签名交易发送给 orderer。过程与 [instantiate.go](instantiate_go.md) 相同，只是调用 lscc 时的第一个参数为 upgrade。

不指定 `-P` 时，新版本使用默认的背书策略，而不是沿用旧版本的策略。
