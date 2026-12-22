### support.go

> 源码版本：Fabric 1.4 及更早版本

SupportImpl 结构实现 endorser.Support 接口，封装 Endorser 需要的其他组件的功能。

#### IsSysCCAndNotInvokableExternal

检查链码是否为不允许外部调用的系统链码。

#### GetTxSimulator

返回指定通道账本的交易模拟器。每个交易使用单独的模拟器，用 txid 区分。

#### GetHistoryQueryExecutor

返回指定通道账本的历史查询器（HistoryQueryExecutor）。

#### GetTransactionByID

根据 txid 获得交易信息。

#### GetLedgerHeight

返回指定通道账本的区块高度。

#### IsSysCC

检查链码是否为系统链码。

#### GetChaincodeDeploymentSpecFS

从本地文件系统读取已安装链码的 ChaincodeDeploymentSpec。

#### Execute

用已配置的装饰器（decorator）处理链码输入，然后调用 `ChaincodeSupport.Execute()` 执行链码。

#### ExecuteLegacyInit

实例化或升级链码时，启动链码并执行其 `Init()` 方法。

#### GetChaincodeDefinition

返回链码的 ccprovider.ChaincodeDefinition 结构。

#### CheckACL

检查签名提案是否符合通道的 ACL 策略。

#### IsJavaCC

检查链码是否用 Java 编写。

#### CheckInstantiationPolicy

检查链码定义中的实例化策略与本地安装包中的是否一致。

#### GetApplicationConfig

获得通道的应用（Application）配置。
