# examples

> 源码版本：Fabric v3.1.5

**主仓库中已经没有 `examples` 目录**，示例集中在 [fabric-samples](https://github.com/hyperledger/fabric-samples) 仓库。

* `test-network`：用脚本启动包含两个组织的测试网络，适合调试；
* `asset-transfer-basic`：链码和客户端的基本示例，有多种语言版本；
* `asset-transfer-private-data`：私有数据的用法；
* `asset-transfer-sbe`：键级背书策略的用法；
* `test-network-nano-bash`：直接运行 Peer 和排序节点的程序，不需要容器，便于修改源码后验证。

主仓库的 `integration/chaincode` 目录中也有一些链码，仅供集成测试使用。
