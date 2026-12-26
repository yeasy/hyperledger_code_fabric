# Hyperledger Fabric Source Code Analysis

This book traces transactions through Hyperledger Fabric, from the client’s first proposal to the peer’s final update to the ledger.

**[Read online](https://baohua.ai/books/hyperledger_code_fabric/en/)** · [Chinese edition](https://baohua.ai/books/hyperledger_code_fabric/) · [Contents on GitHub](https://github.com/yeasy/hyperledger_code_fabric/blob/master/en/SUMMARY.md) · [Download the Markdown and illustrations (ZIP)](https://github.com/yeasy/hyperledger_code_fabric/archive/refs/heads/master.zip)

<img src="cover.png" alt="Cover of Hyperledger Fabric Source Code Analysis" width="210">

Hyperledger Fabric is an open source permissioned blockchain platform for enterprises, hosted by [LF Decentralized Trust](https://www.lfdecentralizedtrust.org/projects/fabric), part of the Linux Foundation. This book is for readers who have worked with Fabric and want to understand how it is implemented. If you are new to blockchains, start with the [Blockchain Guide](https://baohua.ai/books/blockchain_guide/en/).

This book covers the source code of Fabric v3.1.5, and each chapter states its source version at the top. Start with the [transaction walkthrough](process/README.md), then use the package chapters to find implementations. Notes on Fabric 1.4 and earlier are in the [appendix](legacy/README.md).

Each branch covers a different range of Fabric versions:

| Branch | Fabric version | Maintenance |
|---|---|---|
| [`master`](https://github.com/yeasy/hyperledger_code_fabric/tree/master/en) | v3.1.5 | Follows the latest Fabric release |
| [`v1.4`](https://github.com/yeasy/hyperledger_code_fabric/tree/v1.4/en) | 0.6 through 1.4 | Corrections only |
| [`v0.6`](https://github.com/yeasy/hyperledger_code_fabric/tree/v0.6) (in Chinese) | 0.6 | No further updates |

Branches are named after Fabric versions. The tags `0.3` through `0.6` are versions of this book, listed in the [revision history](revision.md).

[Contributions](contribute.md) are welcome.

* [Revision history](revision.md)
* [Contributors](https://github.com/yeasy/hyperledger_code_fabric/graphs/contributors)

<a name="jin-jie-xue-xi"></a>
<a name="jin-jie-yue-du"></a>

## Further Reading

**Blockchain: Principles, Design, and Applications, 2nd ed.**

This book examines the design and implementation of Hyperledger Fabric in depth.

[JD Books](https://item.jd.com/12935394.html) · [Douban Read](https://read.douban.com/ebook/156307759/) · [Errata for the second edition](https://github.com/yeasy/blockchain_guide/wiki/%E3%80%8A%E5%8C%BA%E5%9D%97%E9%93%BE%E5%8E%9F%E7%90%86%E3%80%81%E8%AE%BE%E8%AE%A1%E4%B8%8E%E5%BA%94%E7%94%A8%E3%80%8B2%E7%89%88%E5%8B%98%E8%AF%AF%E8%A1%A8)

<img src="_images/blockchain_book2.png" width="165" alt="Blockchain: Principles, Design, and Applications, 2nd ed. (cover)">

## Support the Project

You can support the project by buying the author a coffee.

![coffee](_images/donate.jpeg)

## Technical Discussion

For technical questions, [open an issue](https://github.com/yeasy/hyperledger_code_fabric/issues).

* QQ group   I: 335626996 (full)
* QQ group  II: 523889325 (full)
* QQ group III: 414919574 (full)
* QQ group  IV: 364824846 (open)

*The book uses [gitbook_gen](https://github.com/yeasy/code_snippet/blob/master/python/gitbook_gen.py) to maintain its structure.*

## License

This book is licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The Hyperledger Fabric source code quoted in it remains under its original [Apache 2.0](https://github.com/hyperledger/fabric/blob/main/LICENSE) license.
