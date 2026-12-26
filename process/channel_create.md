## 创建通道

> 源码版本：Fabric v3.1.5

在 v3.x 中，**创建通道就是让排序节点用创世区块加入通道**。网络中没有系统通道，也没有统一处理创建请求的节点，管理员需要让每个共识节点分别加入。

下图以有三个共识节点的 Raft 通道为例。加入的节点达到多数后，通道才能出块。

![排序节点逐个加入通道，达到多数后开始出块](_images/channel_create.svg)

### 生成创世区块

管理员在 `configtx.yaml` 中定义通道配置，再用 `configtxgen` 生成创世区块：

```bash
configtxgen -profile SampleAppChannelEtcdRaft -channelID mychannel -outputBlock mychannel.block
```

`cmd/configtxgen/main.go` 中的 `doOutputBlock()` 调用 `internal/configtxgen/encoder/encoder.go#NewBootstrapper()` 编码配置，再写入文件。所用的 profile 必须同时包含排序和应用两部分配置。

各组织收到创世区块后，应先核对组织、策略和共识节点列表，再加入通道。

### 加入排序节点

对每个共识节点执行 `osnadmin`：

```bash
osnadmin channel join --channelID mychannel --config-block mychannel.block -o orderer.example.com:9443 --ca-file ca.pem --client-cert client.pem --client-key client.key
```

`cmd/osnadmin/main.go` 确认区块中的通道 ID 与参数一致，然后由 `internal/osnadmin/join.go#Join()` 向节点的管理服务发送 HTTP 请求 `POST /participation/v1/channels`。

管理服务与处理交易的 gRPC 服务分开监听。生产环境应启用 TLS（此时必须验证客户端证书），因为**能够访问管理服务的客户端就能加入或移除通道，不再检查通道策略**。

### 排序节点处理请求

`orderer/common/channelparticipation/restapi.go#HTTPHandler.serveJoin()` 读取区块，并由 `orderer/common/channelparticipation/validator.go#ValidateJoinBlock()` 检查：

* 区块是配置区块，数据哈希正确；
* 配置中不含联盟（Consortiums），否则视为系统通道而拒绝；
* 配置中包含应用部分。

随后，`orderer/common/multichannel/registrar.go#Registrar.JoinChannel()` 完成加入：

1. 确认本节点尚未加入该通道，也没有正在移除该通道。
2. 创建账本，把加入区块保存到 `pendingops` 目录。节点中途停机时，重启后可以继续。
3. 判断本节点是否在共识节点列表中，并据此确定角色。

| 加入区块 | 本节点在共识节点列表中 | 结果 |
|---|---|---|
| 创世区块 | 是 | 调用 `createAsMember()`，立即作为共识节点启动 |
| 创世区块 | 否 | 作为跟随者启动 |
| 后续的配置区块 | 是 | 先作为跟随者拉取已有区块，追上后切换为共识节点 |
| 后续的配置区块 | 否 | 作为跟随者启动 |

### 增加 Raft 共识节点

已有通道[增加节点](https://hyperledger-fabric.readthedocs.io/en/latest/raft_configuration.html)时，先让新节点追上区块，再把它加入共识节点列表。

1. 确认新节点所属的组织已是通道的排序组织。否则，先把组织加入通道。
2. 启动新节点，向它的管理地址执行 `osnadmin channel join`，使用最新的配置区块。确认角色为 `follower`，状态为 `active`，区块高度 `height` 已追上其他节点。
3. 确认原有共识节点都正常，再[更新通道配置](config_update.md)，把新节点加入共识节点列表。检查 `consensusRelation` 是否变为 `consenter`，通道是否继续出块。

共识节点从 3 个增加到 4 个，多数票就从 2 票变为 3 票。如果先改列表，在第 4 个节点追块期间，原有节点再停一个，就只剩 2 票，无法出块。

### 查看结果

加入成功后返回 HTTP 状态码 201 和通道信息，其中：

* `consensusRelation` 表示角色：`consenter` 为共识节点，`follower` 为跟随者。使用后续配置区块加入的共识节点，在拉取区块期间也显示为 `consenter`；
* `status` 表示状态：`active` 为正常运行，`onboarding` 为正在拉取已有区块；
* `height` 表示本地区块高度。

逐个查询排序节点，管理地址和 TLS 参数与该节点加入时相同。

```bash
osnadmin channel list --channelID mychannel -o orderer.example.com:9443 --ca-file ca.pem --client-cert client.pem --client-key client.key
```

不指定 `--channelID` 时，只列出通道名称。**`active` 不代表集群已能出块**，还需要加入足够多的共识节点。Raft 要求超过半数，SmartBFT 要求达到法定数量。

`osnadmin channel remove` 用于移除通道，会删除本节点上该通道的账本。从 v3.1.2 起，`osnadmin` 还支持 `update` 和 `fetch`，分别用于提交配置更新和下载区块。

排序集群启动后，再让 Peer 加入，见 [加入通道](channel_join.md)。

### 与早期版本的差异

* **v2.5：** 支持 `osnadmin`（v2.3 引入），也支持通过系统通道创建通道。
* **v1.4：** 只能执行 `peer channel create`，由客户端把配置更新提交到排序服务，再由系统通道生成新通道的创世区块。

`peer channel create` 在 v3.1.5 中仍然存在，但已弃用。排序节点会因为通道不存在而拒绝该请求。

v1.4 的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/channel_create.md)。
