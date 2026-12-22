### instantiate.go

> 源码版本：Fabric 1.4 及更早版本

响应 `peer chaincode instantiate` 命令，在指定通道上实例化已安装的链码。

例如

```bash
peer chaincode instantiate -C mychannel -n test_cc -c '{"Args":["init","a","100","b","200"]}' -o orderer0:7050 -v 1.0
```

除 README 中列出的参数外，还可以用 `--collections-config` 指定私有数据集合配置。

#### instantiateCmd

创建 `peer chaincode instantiate` 命令，其处理函数为 `chaincodeDeploy()`。

#### chaincodeDeploy

首先调用 `InitCmdFactory()`，初始化 EndorserClient、Signer、BroadcastClient 等结构，然后调用 `instantiate()`，流程如下：

* 根据命令参数，生成 ChaincodeSpec 和 ChaincodeDeploymentSpec（CDS）。CDS 中不包括代码，Peer 会使用本地已安装的代码。
* 创建一个调用 lscc 的 ChaincodeInvocationSpec，参数依次为 deploy、通道 ID、CDS、背书策略、escc、vscc，以及可选的私有数据集合配置，再基于它创建提案（Proposal）。
* 对提案签名，通过 EndorserClient 发送给一个 Peer。Peer 在处理提案时启动链码容器，并执行链码的 `Init()` 方法。
* 根据 Peer 的应答，创建签名的信封（Envelope）结构。

最后，`chaincodeDeploy()` 通过 BroadcastClient 将信封发送给 orderer。

整体流程如下图所示。提案只发给一个 Peer；命令收到 SUCCESS 后结束，此时链码还不可用，要等区块提交。

![peer chaincode instantiate 的执行过程：取得背书、提交排序、验证并提交](../_images/peer_chaincode_instantiate.svg)
