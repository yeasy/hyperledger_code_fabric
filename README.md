# Hyperledger 源码分析之 Fabric

0.6.8 [![Build Status](https://travis-ci.org/yeasy/hyperledger_code_fabric.svg?branch=master)](https://travis-ci.org/yeasy/hyperledger_code_fabric) 

区块链技术是计算机与金融技术成功交融的一大创新，被认为是极具潜力的分布式账本平台的核心技术。如果你还不了解区块链，可以阅读 [区块链技术指南](https://baohua.ai/books/blockchain_guide/)。

作为 Linux 基金会支持的开源分布式账本平台，[Hyperledger](https://hyperledger.org) 受到了众多企业的参与支持和应用。本书将试图剖析 Hyperledger Fabric 项目相关源码，帮助大家深入理解其实现原理。

本书适用于对区块链技术和超级账本 Fabric 项目有一定实践经验，并对其实现感兴趣的读者。

本书正在按 Fabric v3.1.5 逐章更新，目前已完成 [Peer 背书](process/peer_endorse.md)、[排序服务](process/orderer_workflow.md)、[Peer 提交区块](process/peer_commit.md)以及[通道的创建](process/channel_create.md)和[加入](process/channel_join.md)。其余章节分析的是 1.4 及更早版本，各章开头注明了所依据的源码版本。建议先跟着[一笔交易](process/README.md)读懂核心流程，再按包名查阅实现。

各分支对应的 Fabric 版本如下：

| 分支 | Fabric 版本 | 维护方式 |
|---|---|---|
| [`master`](https://github.com/yeasy/hyperledger_code_fabric/tree/master) | v3.1.5，逐章更新中 | 跟踪 Fabric 最新正式版 |
| [`v1.4`](https://github.com/yeasy/hyperledger_code_fabric/tree/v1.4) | 0.6 至 1.4 | 只修正错误 |
| [`v0.6`](https://github.com/yeasy/hyperledger_code_fabric/tree/v0.6) | 0.6 | 不再更新 |

分支按 Fabric 版本命名，标签 `0.3` 至 `0.6` 则是本书的版本号，见[修订记录](revision.md)。

[在线阅读](https://baohua.ai/books/hyperledger_code_fabric/) · [English edition](https://baohua.ai/books/hyperledger_code_fabric/en/) · [全书目录](SUMMARY.md) · [下载全书 Markdown 和插图（ZIP）](https://github.com/yeasy/hyperledger_code_fabric/archive/refs/heads/master.zip)

<img src="_images/cover.png" alt="《Hyperledger 源码分析之 Fabric》封面" width="210">

Hyperledger Fabric 自身仍在快速发展中，生态环境也在蓬勃成长。欢迎 [参与维护项目](contribute.md)。

* [修订记录](revision.md)
* [贡献者名单](https://github.com/yeasy/hyperledger_code_fabric/graphs/contributors)

<a name="jin-jie-xue-xi"></a>
<a name="jin-jie-yue-du"></a>

## 进阶阅读

**《区块链原理、设计与应用》第 2 版**

正式出版，深入讲解 Fabric 的设计与实现。

[京东图书](https://item.jd.com/12935394.html) · [豆瓣电子书](https://read.douban.com/ebook/156307759/) · [第 2 版勘误](https://github.com/yeasy/blockchain_guide/wiki/%E3%80%8A%E5%8C%BA%E5%9D%97%E9%93%BE%E5%8E%9F%E7%90%86%E3%80%81%E8%AE%BE%E8%AE%A1%E4%B8%8E%E5%BA%94%E7%94%A8%E3%80%8B2%E7%89%88%E5%8B%98%E8%AF%AF%E8%A1%A8)

<img src="_images/blockchain_book2.png" width="165" alt="《区块链原理、设计与应用》第 2 版封面">

## 鼓励项目

欢迎鼓励项目一杯 coffee~

![coffee](_images/donate.jpeg)

## 技术交流

技术问题欢迎提交至[本书的 Issues](https://github.com/yeasy/hyperledger_code_fabric/issues)。

* QQ 群   I：335626996（已满）
* QQ 群  II：523889325（已满）
* QQ 群 III：414919574（已满）
* QQ 群  IV：364824846（可加）

*本书结构由 [gitbook_gen](https://github.com/yeasy/code_snippet/blob/master/python/gitbook_gen.py) 维护*。
