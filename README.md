# Hyperledger 源码分析之 Fabric

Hyperledger Fabric 是面向企业的开源许可型区块链平台，由 Linux 基金会旗下的 [LF Decentralized Trust](https://www.lfdecentralizedtrust.org/projects/fabric) 托管。本书剖析 Fabric 的源码，帮助读者理解其实现原理。

本书适合有一定 Fabric 实践经验，并对其实现感兴趣的读者。如果还不了解区块链，可以先阅读 [区块链技术指南](https://baohua.ai/books/blockchain_guide/)。

本书依据 Fabric v3.1.5 的源码，各章开头注明了所依据的版本。建议先跟着[一笔交易](process/README.md)读懂核心流程，再按包名查阅实现。1.4 及更早版本的笔记收录在[附录](legacy/README.md)中。

各分支对应的 Fabric 版本如下：

| 分支 | Fabric 版本 | 维护方式 |
|---|---|---|
| [`master`](https://github.com/yeasy/hyperledger_code_fabric/tree/master) | v3.1.5 | 跟踪 Fabric 最新正式版 |
| [`v1.4`](https://github.com/yeasy/hyperledger_code_fabric/tree/v1.4) | 0.6 至 1.4 | 只修正错误 |
| [`v0.6`](https://github.com/yeasy/hyperledger_code_fabric/tree/v0.6) | 0.6 | 不再更新 |

分支按 Fabric 版本命名，标签 `0.3` 至 `0.6` 则是本书的版本号，见[修订记录](revision.md)。

[在线阅读](https://baohua.ai/books/hyperledger_code_fabric/) · [English edition](https://baohua.ai/books/hyperledger_code_fabric/en/) · [全书目录（GitHub）](https://github.com/yeasy/hyperledger_code_fabric/blob/master/SUMMARY.md) · [下载全书 Markdown 和插图（ZIP）](https://github.com/yeasy/hyperledger_code_fabric/archive/refs/heads/master.zip)

<img src="_images/cover.png" alt="《Hyperledger 源码分析之 Fabric》封面" width="210">

欢迎[参与维护本书](contribute.md)。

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

欢迎请作者喝一杯咖啡，支持本书。

![coffee](_images/donate.jpeg)

## 技术交流

技术问题欢迎提交至[本书的 Issues](https://github.com/yeasy/hyperledger_code_fabric/issues)。

* QQ 群   I：335626996（已满）
* QQ 群  II：523889325（已满）
* QQ 群 III：414919574（已满）
* QQ 群  IV：364824846（可加）

*本书结构由 [gitbook_gen](https://github.com/yeasy/code_snippet/blob/master/python/gitbook_gen.py) 维护*。

## 许可证

本书采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 许可证。书中引用的 Hyperledger Fabric 源码仍适用其原有的 [Apache 2.0](https://github.com/hyperledger/fabric/blob/main/LICENSE) 许可证。
