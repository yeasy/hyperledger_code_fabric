### update.go

> 源码版本：Fabric 1.4 及更早版本

`peer channel update` 命令的入口。

处理函数 `update()` 先调用 InitCmdFactory 进行初始化，后续流程如下。

* 读取 `-f` 指定的配置更新交易文件，用 `UnmarshalEnvelope()` 解码为 Envelope 结构；
* 调用 `sanityCheckAndSignConfigTx()` 检查交易并追加签名；
* 调用 `broadcastClient.Send()` 发送给 orderer。
