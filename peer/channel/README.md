## channel

> 源码版本：Fabric 1.4 及更早版本

负责 `peer channel` 子命令。

* create：创建一个新的通道（channel）。根据指定的配置交易文件或默认配置创建信封（Envelope），签名后发送给 orderer，并把新通道的创世区块写到本地文件，默认为 `<channelID>.block`。
* fetch：获取通道中的指定区块，可选 newest、oldest、config（最新配置区块）或区块号，写到本地文件，默认为 `<channelID>_<区块>.block`。指定了 `-o` 时从 orderer 获取，否则从 Peer 获取。
* join：让 Peer 加入某个通道。读取本地的创世区块文件，创建 CONFIG 类型的提案，调用系统链码 cscc 的 JoinChain 方法。
* list：列出 Peer 加入的所有通道。创建 ENDORSER\_TRANSACTION 类型的提案，调用系统链码 cscc 的 GetChannels 方法。
* update：把配置更新交易签名后发送给 orderer。
* signconfigtx：为配置更新交易文件添加签名。
* getinfo：查询通道的区块链信息，包括高度和最新区块哈希。

各子命令支持的主要参数如下。

| 命令 | -b 区块文件路径 | -c 通道 ID | -f 配置交易文件路径 | -o orderer 地址 | --tls | --cafile TLS 根证书路径 |
| -- | -- | -- | -- | -- | -- | -- |
| create | 不支持 | 必需 | 可选 | 必需 | 可选 | 可选 |
| fetch | 不支持 | 必需 | 不支持 | 可选 | 可选 | 可选 |
| join | 必需 | 不支持 | 不支持 | 忽略 | 忽略 | 忽略 |
| list | 不支持 | 不支持 | 不支持 | 忽略 | 忽略 | 忽略 |
| update | 不支持 | 必需 | 必需 | 必需 | 可选 | 可选 |
| signconfigtx | 不支持 | 不支持 | 必需 | 忽略 | 忽略 | 忽略 |
| getinfo | 不支持 | 必需 | 不支持 | 忽略 | 忽略 | 忽略 |

“不支持”表示传入该参数会报错。后三列是 `peer channel` 的公共参数，所有子命令都能接受，“忽略”表示传入后不起作用。启用 `--tls` 时需要提供 `--cafile`。
