# 核心过程

客户端提交了一笔交易，账本状态什么时候才会改变？沿着一笔交易看四步。本部分各章分析的是 Fabric v3.1.5。

1. [调用链码](cc_invoke.md)。客户端签署提案，发给背书节点。
2. [背书](peer_endorse.md)。背书节点模拟执行交易，对结果签名。
3. [排序](orderer_workflow.md)。客户端把带有背书的交易发给排序服务。排序服务按通道对交易排序，打包成区块。
4. [验证与提交](peer_commit.md)。Peer 节点把区块追加到账本，只有通过验证的交易才会更新世界状态。

各种数据如何保存、查询和恢复，见[账本的存储和恢复](ledger.md)。如何修改通道配置，签名是否足够由什么决定，见[通道配置更新和策略检查](config_update.md)。Peer 之间如何通信和交换私有数据，见 [Gossip 和私有数据分发](gossip.md)。客户端如何得知应由哪些节点背书，见[服务发现](discovery.md)。如何编译、调试和定位问题，见[调试和排查](debugging.md)。

阅读源码时，可对照 Fabric 文档中[最新版](https://hyperledger-fabric.readthedocs.io/en/latest/txflow.html)和 [1.4 版](https://hyperledger-fabric.readthedocs.io/en/release-1.4/txflow.html)的交易流程。
