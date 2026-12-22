## 批准和提交链码定义

> 源码版本：Fabric v3.1.5

旧版本用一次实例化（instantiate）使链码在通道中生效。从 v2.0 起，这一步改为先由各组织分别批准链码定义，再提交到通道。**在默认策略下，一个组织无法单独决定通道中运行哪个链码。**

打包和安装见 [打包和安装链码](cc_install.md)。

### 链码定义

链码定义（ChaincodeDefinition）是各组织就链码达成一致的内容，包括：

* 名称和版本；
* 序号（sequence），从 1 开始，每次更新加 1；
* 背书策略，默认引用通道的 `/Channel/Application/Endorsement`；
* 私有数据集合；
* 背书插件和验证插件；
* 是否需要初始化。

链码包 ID 不属于链码定义，由各组织在批准时分别指定。

### 批准

每个组织执行一次：

```bash
peer lifecycle chaincode approveformyorg --channelID mychannel --name basic --version 1.0 --sequence 1 --package-id <链码包 ID> -o orderer.example.com:7050
```

`internal/peer/lifecycle/chaincode/approveformyorg.go#ApproverForMyOrg.Approve()` 收集背书后，把交易提交到排序服务，并默认等待交易提交。

Peer 上的 `core/chaincode/lifecycle/lifecycle.go#ExternalFunctions.ApproveChaincodeDefinitionForOrg()` 检查序号：只能比当前序号大 1，或等于当前序号。等于时，定义必须与已提交的相同。随后，把定义和链码包 ID 写入本组织的隐式私有数据集合 `_implicit_org_<MSP ID>`。因此：

* 只有本组织的 Peer 保存原文，其他组织只能看到哈希；
* 只需要本组织背书；
* 只需批准一次，本组织的所有 Peer 都会获得结果。

不打算运行链码的组织，批准时可以不指定链码包 ID。

### 检查

```bash
peer lifecycle chaincode checkcommitreadiness --channelID mychannel --name basic --version 1.0 --sequence 1
```

`ExternalFunctions.CheckCommitReadiness()` 计算给定定义的哈希，与各组织私有数据集合中的哈希比较，返回每个组织是否已批准**相同的定义**。如果某个组织的结果为 false，表示它尚未批准该序号的定义，或者批准的参数不一致。加上 `--inspect` 参数可以查看不一致的项。

### 提交

足够多的组织批准后，由其中一个组织提交：

```bash
peer lifecycle chaincode commit --channelID mychannel --name basic --version 1.0 --sequence 1 -o orderer.example.com:7050 --peerAddresses peer0.org1.example.com:7051 --peerAddresses peer0.org2.example.com:9051
```

命令中应指定多个组织的 Peer，以收集足够的背书。

每个背书节点调用 `core/chaincode/lifecycle/scc.go#Invocation.CommitChaincodeDefinition()`，确认序号正好比当前序号大 1，并且**本组织已批准相同的定义**，否则拒绝背书。

提交后的验证使用通道的 `LifecycleEndorsement` 策略，默认要求过半数组织背书。这样，每个背书都代表一个组织的同意，满足策略就说明已有足够多的组织批准。

交易有效时，链码定义写入 `_lifecycle` 的公开状态，全通道可见。

### 生效

提交区块时，`core/chaincode/lifecycle/cache.go#Cache.HandleStateUpdates()` 更新本地缓存。本组织已批准该定义，且本节点已安装对应的链码包时，在后台启动链码。

尚未批准的组织不能为该链码背书，但它的 Peer 仍会验证并提交相关交易。该组织可以在定义提交后补充批准。

要求初始化的链码，每个新版本都需要先执行一次带 `--isInit` 的调用，才能处理其他交易。

### 升级

更新链码时，使用新的序号重新批准和提交：

* **修改代码：** 先安装新的链码包，再使用新的版本号；
* **只修改背书策略或私有数据集合：** 不需要重新安装。

更新后，如果旧链码包不再被任何通道使用，Peer 会将它停止。外部链码服务不由 Peer 启动，需要自行停止。

### 与早期版本的差异

* **v2.5：** 过程相同，但 `checkcommitreadiness` 没有 `--inspect` 参数。通道没有启用 `V2_0` 应用能力时，仍使用 `peer chaincode instantiate`。
* **v1.4：** 由一个组织执行实例化，提交者的身份满足实例化策略即可，默认为通道内任一组织的管理员，不需要其他组织批准。

**旧生命周期从 v3.0 起已移除。** 把 Peer 升级到 v3.x 之前，应先在所有通道启用 `V2_0` 或 `V2_5` 应用能力，并用新生命周期重新部署全部链码。

v1.4 的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/cc_instantiate.md)。
