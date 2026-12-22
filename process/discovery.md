## 服务发现

> 源码版本：Fabric v3.1.5

客户端提交交易前，需要知道有哪些节点、应由哪些节点背书。这些信息会随着节点上下线、链码升级和配置更新而变化，因此不适合写在客户端配置中。**服务发现根据通道当前的配置、策略和在线节点，实时计算结果。**

使用 [Gateway](cc_invoke.md) 的应用程序不需要自己调用服务发现，Gateway 会在 Peer 内部使用它。

### 查询类型

`discovery/service.go#Service.Discover()` 处理请求。一个请求可以包含多个查询：

| 查询 | 处理函数 | 结果 |
|---|---|---|
| 通道配置 | `configQuery()` | 各组织的 MSP 信息和排序节点地址 |
| 通道成员 | `channelMembershipResponse()` | 通道内在线的 Peer |
| 背书节点 | `chaincodeQuery()` | 满足背书策略的节点组合 |
| 本地成员 | `localMembershipResponse()` | 本节点认识的全部在线 Peer，不限于某个通道 |

节点信息来自 Gossip，因此 [Gossip 配置](gossip.md)直接影响查询结果。没有设置 `externalEndpoint` 的节点不会出现在任何查询结果和背书方案中，对本组织也是如此。

### 检查权限

`Service.processQuery()` 在处理查询前检查请求者的权限：

* **通道查询：** 须满足 `/Channel/Application/Writers` 策略；
* **本地查询：** 默认只允许本组织的管理员。`peer.discovery.orgMembersAllowedAccess` 设为 true 时，本组织的成员也可以查询。

`validateStructure()` 还可以核对请求中的客户端 TLS 证书哈希，防止请求被他人截取后重复使用。但在 v3.1.5 中，`NewService()` 没有保存 TLS 配置，**这项检查实际上不会执行**。是否要求客户端提供 TLS 证书，只取决于 `peer.tls.clientAuthRequired`。

验证签名的开销较大，`discovery/authcache.go` 缓存检查结果。通道配置更新后，该通道的缓存全部失效。

通道不存在和没有权限时，都返回 `access denied`，具体原因只写入 Peer 日志。

### 计算背书方案

下图以背书策略 `OR(AND(Org1, Org2), AND(Org1, Org3))` 为例，说明如何由节点和策略得到方案。

![由在线节点和背书策略计算背书方案](_images/discovery_endorsers.svg)

`discovery/endorsement/endorsement.go#endorsementAnalyzer.PeersForEndorsement()` 根据链码调用信息（ChaincodeInterest）计算方案。调用信息包括要调用的链码、涉及的私有数据集合和键级背书策略。

#### 筛选节点

`peersByCriteria()` 找出已加入通道的节点。如果交易要读取私有数据，还要求节点所属的组织可以访问相应的集合。随后去掉不在线的节点。

#### 合并策略

`computePrincipalSets()` 取得所有相关的背书策略，把每个策略展开为若干种身份组合，再把各策略的组合合并。因此，一笔交易调用多个链码时，结果会同时满足所有链码的策略。

#### 生成方案

`computeEndorsementResponse()` 判断每个节点满足哪些身份条件，生成两部分结果：

* **节点分组**（EndorsersByGroups）：每组中的节点可以互相替代；
* **方案**（Layouts）：每种方案列出需要从各组选择多少个节点。

例如，背书策略为 `OR(AND(Org1, Org2), AND(Org1, Org3))` 时，结果示意如下：

```text
分组：G1 = Org1 的节点，G2 = Org2 的节点，G3 = Org3 的节点
方案一：G1 选 1 个，G2 选 1 个
方案二：G1 选 1 个，G3 选 1 个
```

最后，`filterOutUnsatisfiedLayouts()` 去掉节点不足的方案。计算节点数量时，只包括已安装并批准全部相关链码的节点。

### Gateway 如何使用

Gateway 直接调用上述函数，不经过 gRPC 接口。`internal/pkg/gateway/registry.go#registry.endorsementPlan()` 取得方案后，优先选择区块高度较高的节点。某个节点背书失败时，换用同组的其他节点；该组没有可用节点时，换用其他方案。

以上是提交交易时的处理。只查询数据时，Gateway 选择一个节点执行即可。

客户端一般不必预先说明会访问哪些链码和集合。Gateway 先在一个节点上模拟执行交易，从结果中得到调用信息，再计算方案。遇到以下情况时，Gateway 返回错误，客户端需要指定背书组织后重试。此时 Gateway 不再计算方案，由客户端负责满足背书策略：

* 交易包含 transient 数据，而 Gateway 所在组织没有可用的背书节点；
* 交易包含 transient 数据，而背书策略需要集合成员以外的组织。

直接调用服务发现的客户端则必须自己提供完整信息，否则得到的方案可能不满足背书策略。

### 使用命令行查询

`discover` 命令可以直接查询，便于检查网络状态：

```bash
discover --configFile conf.yaml endorsers --channel mychannel \
  --server peer0.org1.example.com:7051 --chaincode mycc
```

`endorsers` 可以换成 `peers` 或 `config`，用于查询成员和配置。身份和 TLS 证书先用 `saveConfig` 子命令保存到配置文件。

### 常见错误

| 错误信息 | 原因 |
|---|---|
| `access denied` | 签名者不满足策略，或通道名称错误 |
| `no peer combination can satisfy the endorsement policy` | 策略所需组织的节点不在线、因 Gossip 配置错误而不可见，或无权访问涉及的集合 |
| `required chaincodes are not installed on sufficient peers` | 节点在线，但没有安装或批准链码 |

直接调用服务发现的客户端看不到后两条信息，只收到 `failed constructing descriptor for ...`，具体原因在 Peer 日志中。通过 Gateway 提交交易时，错误信息以 `no combination of peers can be derived which satisfy the endorsement policy` 开头，随后附有具体原因。

这些错误大多不是服务发现本身的问题。应先用 `discover peers` 确认能看到哪些节点，以及节点上有哪些链码。

### 与早期版本的差异

* **v2.5：** 实现基本相同。
* **v1.4：** 已提供服务发现，但没有 Gateway，由客户端 SDK 调用。计算背书方案时不考虑键级背书策略。
