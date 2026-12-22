#### configtxgen

> 源码版本：Fabric 1.4 及更早版本

configtxgen 是离线工具，入口为 main.go，主要功能包括：

* 生成启动 Orderer 所需的创世区块，并检查区块内容；
* 生成创建通道所需的配置交易，并检查交易内容；
* 生成更新锚节点的配置交易；
* 打印 configtx.yaml 中的组织定义。

`-configPath` 参数用于指定 configtx.yaml 所在的目录。未指定时，如果设置了环境变量 `$FABRIC_CFG_PATH`，则只在该路径下查找；否则依次查找当前路径和 `/etc/hyperledger/fabric`。

main 方法先调用 `factory.InitFactories(nil)`，以默认选项初始化 BCCSP，再加载 configtx.yaml，最后根据参数调用对应的方法。

| 参数 | 方法 | 作用 |
| --- | --- | --- |
| `-outputBlock` | doOutputBlock | 生成创世区块 |
| `-outputCreateChannelTx` | doOutputChannelCreateTx | 生成创建通道的交易 |
| `-inspectBlock` | doInspectBlock | 以 JSON 格式打印区块内容 |
| `-inspectChannelCreateTx` | doInspectChannelCreateTx | 以 JSON 格式打印交易内容 |
| `-outputAnchorPeersUpdate` | doOutputAnchorPeersUpdate | 生成更新锚节点的交易 |
| `-printOrg` | doPrintOrg | 以 JSON 格式打印组织定义 |

其中，生成区块和交易的操作还使用 `-profile`（默认为 SampleInsecureSolo）和 `-channelID` 两个参数。

##### doOutputBlock

* 检查配置。缺少 Orderer 部分时报错；缺少 Consortiums 部分时只打印警告，但生成的区块不能用于启动 Orderer。
* 调用 `encoder.New(config)` 的 `GenesisBlockForChannel(channelID)` 方法，生成指定通道的创世区块，其核心数据是一个 ConfigEnvelope 结构。
* 将区块写入指定路径。

##### doOutputChannelCreateTx

* 调用 `encoder.MakeChannelCreationTransaction` 生成创建通道的交易，此时交易尚未签名。如果通过 `-channelCreateTxBaseProfile` 指定了系统通道的配置，则改用 `encoder.MakeChannelCreationTransactionWithSystemChannelContext`，允许修改 Application 以外的参数。
* 将交易写入指定路径。

##### doOutputAnchorPeersUpdate

生成更新锚节点的 CONFIG_UPDATE 交易，写入指定路径。组织由 `-asOrg` 参数指定。由于读写集中的版本号是固定的，该交易只适用于以默认方式创建的通道，且只能用于首次更新。
