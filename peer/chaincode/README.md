## chaincode

> 源码版本：Fabric 1.4 及更早版本

负责 `peer chaincode` 子命令。

* install、instantiate、upgrade、invoke、query 和 list 的过程类似，都是创建提案（Proposal），签名后发给 Peer，再处理返回的 ProposalResponse。
* instantiate、upgrade 和 invoke 还需要根据应答创建签名交易（SignedTX），发送给 orderer。
* package 和 signpackage 是本地操作。

各子命令支持的主要参数如下。其中 list 只使用 `-C`，查询已实例化的链码（`--instantiated`）时必需；signpackage 不使用这些参数，只需依次给出输入和输出的包文件。

| 命令 | -C 通道 | -c 链码参数 | -E escc | -n 名称 | -o orderer | -p 路径 | -P 背书策略 | -v 版本 | -V vscc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| install | 不支持 | 可选 | 不支持 | 必需 | 忽略 | 必需 | 不支持 | 必需 | 不支持 |
| instantiate | 必需 | 必需 | 可选 | 必需 | 可选 | 不支持 | 可选 | 必需 | 可选 |
| upgrade | 必需 | 必需 | 可选 | 必需 | 可选 | 忽略 | 可选 | 必需 | 可选 |
| package | 不支持 | 可选 | 不支持 | 必需 | 忽略 | 必需 | 不支持 | 必需 | 不支持 |
| invoke | 必需 | 必需 | 不支持 | 必需 | 可选 | 不支持 | 不支持 | 不支持 | 不支持 |
| query | 必需 | 必需 | 不支持 | 必需 | 忽略 | 不支持 | 不支持 | 不支持 | 不支持 |

* 不支持：传入该参数会报错。
* 忽略：命令接受该参数，但不起作用。
* 可选：不指定时使用默认值，或自动获取。不指定 `-o` 时，从通道配置中获取 orderer 地址。
* 必需：必须指定。install 直接安装已打包的文件时，不需要 `-n`、`-p` 和 `-v`。
