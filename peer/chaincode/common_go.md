### common.go

> 源码版本：Fabric 1.4 及更早版本

提供各子命令共用的方法。

#### checkSpec

调用 `platformRegistry.ValidateSpec()`，按链码语言检查 ChaincodeSpec 中的路径是否有效。

#### getChaincodeDeploymentSpec

构造并返回 ChaincodeDeploymentSpec 结构。install 和 package 需要打包代码（参数 crtPkg 为 true），此时如果不是开发模式：

* 调用 `checkSpec()` 检查链码描述；
* 调用 `container.GetChaincodePackageBytes()` 读取本地源码，按语言打包为 .tar.gz 数据，写入 CodePackage 字段，具体见 [platforms](../../core/chaincode/platforms/README.md)。

instantiate 和 upgrade 不打包代码，CodePackage 为空。

#### getChaincodeSpec

* 调用 `checkChaincodeCmdParams()` 检查命令参数是否有效；
* 命令参数已解析到 chaincode.go 定义的全局变量中，用它们构造 pb.ChaincodeSpec 结构。

#### chaincodeInvokeOrQuery(cmd \*cobra.Command, invoke bool, cf \*ChaincodeCmdFactory)

invoke 和 query 命令的入口方法。

* 调用 `getChaincodeSpec()` 获取链码描述，包括链码名称和调用参数；
* 调用 `ChaincodeInvokeOrQuery()` 完成调用，得到 ProposalResponse；
* 如果应答中没有背书，返回错误；
* 对于 invoke，从应答中解码出 ChaincodeAction，把其中的链码返回结果写入日志；对于 query，输出 Response.Payload，默认按字符串输出，`-r` 输出原始字节，`-x` 输出十六进制，两者不能同时使用。

#### getCollectionConfigFromFile 和 getCollectionConfigFromBytes

读取 JSON 格式的私有数据集合（Collection）配置，转换为序列化的 CollectionConfigPackage 结构。

#### InitCmdFactory

根据子命令的需要创建客户端，保存在 ChaincodeCmdFactory 中返回。

* 如果需要连接 Peer，为每个 Peer 地址创建 EndorserClient 和 DeliverClient。只有 invoke 支持指定多个 Peer；
* 获取客户端 TLS 证书和默认签名身份；
* 如果需要连接 orderer，创建 BroadcastClient。未指定 orderer 地址时，先通过 Peer 查询通道配置中的 orderer 地址，取第一个。

#### ChaincodeInvokeOrQuery(spec \*pb.ChaincodeSpec...)

真正执行链码调用。

* 构造 ChaincodeInvocationSpec，创建提案并签名；
* 依次调用各 EndorserClient 的 `ProcessProposal()`，由 Peer 执行提案并背书；
* 对于 query，直接返回第一个应答；
* 对于 invoke，如果第一个应答的状态码不小于 400，直接返回，不再发送交易。否则调用 `CreateSignedTx()`，用所有应答组装签名交易，通过 BroadcastClient 发送给 orderer。各应答的内容须一致；
* 如果指定了 `--waitForEvent`，等待所指定的 Peer 都提交该交易，默认最多等待 30 秒。
