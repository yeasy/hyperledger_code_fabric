# 核心过程

客户端提交了一笔交易，账本状态什么时候才会改变？以 Fabric 1.x 为例，沿着一笔交易看四步。

1. [调用链码](cc_invoke.md)。客户端签署提案，发给背书节点。
2. [背书](peer_endorse.md)。背书节点模拟执行交易，对结果签名。
3. [排序](orderer_workflow.md)。客户端把带有背书的交易发给排序服务。排序服务按通道对交易排序，打包成区块。
4. [验证与提交](peer_commit.md)。Peer 节点把区块追加到账本，只有通过验证的交易才会更新世界状态。

阅读源码时可对照 [Fabric 1.4 的交易流程](https://hyperledger-fabric.readthedocs.io/en/release-1.4/txflow.html)。
