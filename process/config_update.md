## 通道配置更新和策略检查

> 源码版本：Fabric v3.1.5

增加组织、调整区块大小、修改访问控制，都要更新通道配置。**配置中的每一项都有自己的修改策略，签名满足所涉及各项的策略后，更新才能生效。** 本章先介绍配置的结构和更新过程，再说明策略如何检查。

下图以增加组织 3 为例，列出更新的内容和处理过程。

![增加组织 3 时，配置更新的内容和检查](_images/config_update.svg)

### 配置的结构

通道配置是一棵树，保存在配置区块中。每个配置组（ConfigGroup）包含下级组、值（Values）和策略（Policies）：

```text
Channel
├── Orderer             出块参数、共识类型、共识节点
│   └── 排序组织         MSP、排序节点地址
└── Application         应用能力、ACL、链码的默认策略
    └── 应用组织         MSP、锚节点
```

每一项都有以下属性：

* `version`，修改一次加 1；
* `mod_policy`，修改该项所需满足的策略。`configtxgen` 生成的配置一般为 `Admins`。

整个配置还有一个序号（sequence），每次更新加 1。

### 准备更新

客户端不能直接提交新的配置，而是提交配置更新（ConfigUpdate）。它由两部分组成：

* **读集：** 更新所依据的配置项和版本；
* **写集：** 更新后的配置项，被修改项的版本加 1。

增加或删除一个组织时，变化的是上级组的成员，因此增加的是上级组的版本。

以下命令根据修改前后的配置计算更新，由 `internal/configtxlator/update/update.go#Compute()` 实现：

```bash
configtxlator compute_update --channel_id mychannel \
  --original config.pb --updated modified_config.pb --output update.pb
```

将结果封装为 `CONFIG_UPDATE` 类型的消息后，各组织的管理员依次执行 `peer channel signconfigtx` 添加签名，最后由一个管理员执行 `peer channel update` 提交。后一条命令也会添加签名。

### 检查更新

排序节点的 `common/configtx/validator.go#ValidatorImpl.ProposeConfigUpdate()` 调用 `authorizeUpdate()`，按以下步骤检查：

1. 通道名称与当前通道一致。
2. `verifyReadSet()` 检查读集中各项的版本与当前配置相同。如果其他更新已经先生效，且修改了这些项，则拒绝。
3. `computeDeltaSet()` 比较读集和写集，找出版本发生变化的项。
4. `verifyDeltaSet()` 逐项检查：版本必须刚好加 1，签名必须满足该项**当前的** `mod_policy`。新增的项版本为 0，权限由上级组的检查保证。
5. 把修改合并到当前配置，生成完整的新配置，序号加 1。

`orderer/common/multichannel/chainsupport.go#ChainSupport.ProposeConfigUpdate()` 随后根据新配置创建 `Bundle`，确认排序节点支持新配置要求的能力，再调用 `common/channelconfig/bundle.go#Bundle.ValidateNew()` 拒绝不允许的变化，例如修改组织的 MSP ID，最后检查共识元数据。因此，签名足够的更新仍可能被拒绝。

互不相关的修改应当分开提交，以减少每次更新需要参与的组织。

### 使配置生效

通过检查的配置单独成块，经过共识后分发给所有节点：

* **排序节点** 由 `orderer/common/multichannel/blockwriter.go#BlockWriter.WriteConfigBlock()` 更新本地配置，再写入区块。
* **Peer** 在验证区块时，由 `core/peer/channel.go#Channel.Apply()` 重新检查更新，确认它能得出区块中的配置，再替换当前配置。

替换配置时，`common/channelconfig/bundlesource.go#BundleSource.Update()` 依次调用已注册的回调函数，例如在 Peer 上更新 Gossip 成员、TLS 根证书和 MSP，不需要重启。

新配置可能要求当前版本不支持的能力（capability）。接收更新的排序节点会检查通道能力和排序能力，不支持时拒绝更新。更新一旦写入区块，不支持相应能力的节点在应用配置时就会停止运行：排序节点检查通道能力和排序能力，Peer 检查通道能力和应用能力。因此，**应先升级所有节点，再启用新的能力**。

### 策略的类型

策略的作用是判断一组签名是否满足条件。通道配置使用两种策略：

| 类型 | 示例 | 含义 |
|---|---|---|
| 签名策略（Signature） | `OR('Org1MSP.admin')` | 直接指定需要哪些身份签名 |
| 隐式元策略（ImplicitMeta） | `MAJORITY Admins` | 汇总下一级各组中指定名称的策略，此例为 `Admins` |

隐式元策略支持三种规则：`ANY` 满足任意一个，`ALL` 满足全部，`MAJORITY` 满足过半数。没有下级组时，三种规则都直接通过。示例配置中，常用策略如下：

| 策略 | 规则 | 主要用途 |
|---|---|---|
| `/Channel/Application/Readers` | `ANY Readers` | 查询区块、接收事件 |
| `/Channel/Application/Writers` | `ANY Writers` | 提交提案 |
| `/Channel/Application/Admins` | `MAJORITY Admins` | 增加组织、修改 ACL |
| `/Channel/Application/Endorsement` | `MAJORITY Endorsement` | 链码的默认背书策略 |
| `/Channel/Orderer/Admins` | `MAJORITY Admins` | 修改出块参数和共识节点 |

### 查找策略

`common/policies/policy.go#NewManagerImpl()` 按配置的层次创建策略管理器。引用策略有两种方式：

* **绝对路径**，以 `/` 开头，例如 `/Channel/Application/Admins`；
* **相对路径**，例如 `Admins`，对于值和策略，从所在的组开始查找；对于配置组，从该组自身开始查找。

因此，同样是 `Admins`，含义取决于所在位置：

* 修改 Org1 的锚节点，由 Org1 自己的 `Admins` 决定，只需本组织签名；
* 向 `Application` 组增加组织，由 `/Channel/Application/Admins` 决定，默认需要过半数组织签名。

**找不到策略时一律拒绝，不会放行。** 隐式元策略汇总下级时，没有定义该策略的组织也计入总数，但永远不会满足。例如，两个组织中有一个没有定义 `Endorsement`，`MAJORITY Endorsement` 就无法满足。

### 检查签名

`common/policies/policy.go#SignatureSetToValidIdentities()` 先处理签名：

1. 解析签名者的身份，忽略无法识别的身份。
2. 去除重复的身份，每个身份只计算一次。
3. 验证签名，忽略无效的签名。

剩余的身份交给 `common/cauthdsl/cauthdsl.go#compile()` 生成的函数检查。签名策略中的每个条件需要一个不同的身份，**同一个身份不能满足两个条件**。例如，`AND('Org1MSP.member','Org1MSP.admin')` 需要两个身份签名。

该函数按顺序为每个条件选择第一个符合的身份，不会尝试其他组合。对于上面的策略，如果管理员的签名排在前面，就会先用于满足 `member`，检查可能因此失败。编写策略时，应把要求更严格的条件放在前面。

### 常见错误

| 错误信息 | 原因 |
|---|---|
| `policy for ... not satisfied` | 签名不足，或签名者不是管理员 |
| `proposed update requires that key ... be at version`、`attempt to set key ... to version` | 配置已被其他更新修改，需要重新计算 |
| `delta set was empty` | 更新不包含任何修改 |
| `no differences detected` | 修改前后的配置相同，由 `configtxlator` 返回 |

第一种错误在排序节点日志中有对应的警告，列出配置项、策略和签名者的身份。

### 与早期版本的差异

* **v2.5：** 更新和检查过程基本相同，但没有 SmartBFT 的共识节点列表和相应的区块验证策略。仍支持系统通道，也可以不使用系统通道，直接管理各通道。
* **v1.4：** 检查过程基本相同，同时通过系统通道管理联盟和创建通道，v3.x 已移除系统通道。

### 相关章节

* [Orderer 节点 Broadcast gRPC 调用处理](orderer_broadcast.md)：排序节点如何接收配置更新。
* [创建通道](channel_create.md)：如何生成初始配置。
