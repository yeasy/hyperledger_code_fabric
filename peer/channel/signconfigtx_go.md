### signconfigtx.go

> 源码版本：Fabric 1.4 及更早版本

`peer channel signconfigtx` 命令的入口。

处理函数 `sign()` 先调用 InitCmdFactory 进行初始化，再对 `-f` 指定的配置更新交易文件签名，流程如下。整个过程不连接 Peer 和 orderer。

* 读取文件，用 `UnmarshalEnvelope()` 解码为 Envelope 结构；
* 调用 `sanityCheckAndSignConfigTx()` 检查交易，并追加一个本地身份的签名；
* 编码后写回原文件。
