### create.go

> 源码版本：Fabric 1.4 及更早版本

`peer channel create` 命令的入口。

执行过程如下图所示。SUCCESS 只表示交易已交给共识，通道建成后客户端才能取到创世区块。

![peer channel create 的执行过程：提交交易、创建通道、取回创世区块](../_images/channel_create.svg)

`create()` 方法先调用 InitCmdFactory 进行初始化，然后调用 `executeCreate()`，流程如下。

* 客户端调用 `sendCreateChainTransaction()`，得到创建通道的配置交易。如果用 `-f` 指定了交易文件，直接读取为 Envelope 结构；否则根据 SampleSingleMSPChannel 模板生成。交易类型为 CONFIG\_UPDATE，其 Payload.Data 是一个 ConfigUpdateEnvelope 结构。
* `sanityCheckAndSignConfigTx()` 检查交易类型和通道 ID，添加本地身份的签名，之后通过 BroadcastClient 发送给 orderer。
* orderer 收到消息后，发现指定的通道还不存在，按创建通道处理：
    * 检查交易指定的联盟（Consortium）存在，并且通道应用（Application）配置中的组织都属于该联盟；
    * 以系统通道配置为模板生成新通道的配置，其中 Application 部分的修改策略（mod\_policy）来自联盟的 ChannelCreationPolicy；
    * 在模板上应用交易中的配置更新，得到新通道的完整配置，封装为 ORDERER\_TRANSACTION 类型的交易；
    * 将该交易提交到系统通道排序，排序完成后创建新通道及其创世区块。
* 客户端反复向 orderer 请求新通道的创世区块，直到成功，或超过 `--timeout` 指定的时间（默认 10 秒）。
* 客户端将收到的区块写入本地文件，默认为 `<channelID>.block`。后续加入该通道的节点需要使用这个文件。
