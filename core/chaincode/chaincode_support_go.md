### chaincode\_support.go

> 源码版本：Fabric 1.4 及更早版本

主要实现 ChaincodeSupport 结构，这是 Peer 侧管理链码的主要数据结构，在 Peer 启动时创建。

```go
type ChaincodeSupport struct {
	Keepalive        time.Duration
	ExecuteTimeout   time.Duration
	UserRunsCC       bool
	Runtime          Runtime
	ACLProvider      ACLProvider
	HandlerRegistry  *HandlerRegistry
	Launcher         Launcher
	SystemCCProvider sysccprovider.SystemChaincodeProvider
	Lifecycle        Lifecycle
	appConfig        ApplicationConfigRetriever
	HandlerMetrics   *HandlerMetrics
	LaunchMetrics    *LaunchMetrics
}
```

其中，HandlerRegistry 的 handlers 字典维护各个已注册链码的 Handler，键为“链码名称:版本”。launching 字典记录启动过的链码，避免多个请求同时启动同一个链码。

```go
type HandlerRegistry struct {
	allowUnsolicitedRegistration bool // from cs.userRunsCC

	mutex     sync.Mutex              // lock covering handlers and launching
	handlers  map[string]*Handler     // chaincode cname to associated handler
	launching map[string]*LaunchState // launching chaincodes to LaunchState
}
```

只有在开发模式（UserRunsCC 为 true）下，才接受不是由 Peer 启动的链码注册。

方法主要包括：

* `Execute(txParams *ccprovider.TransactionParams, cccid *ccprovider.CCContext, input *pb.ChaincodeInput) (*pb.Response, *pb.ChaincodeEvent, error)`：执行链码，返回应答和链码事件。如果链码还没有启动，会先启动。执行时间超过 `chaincode.executetimeout` 时返回错误，示例配置为 30 秒。
* `ExecuteLegacyInit()`：实例化或升级时，启动链码并执行其 `Init()` 方法。
* `Launch(chainID, chaincodeName, chaincodeVersion string, qe ledger.QueryExecutor) (*Handler, error)`：返回链码的 Handler。如果链码还没有启动，则启动并等待其完成注册。等待时间不超过 `chaincode.startuptimeout`，示例配置为 300 秒。
* `Register(stream pb.ChaincodeSupport_RegisterServer) error`：gRPC 服务方法，链码通过它连接 Peer，内部调用 `HandleChaincodeStream()`。
* `HandleChaincodeStream(stream ccintf.ChaincodeStream) error`：为链码的消息流创建 Handler，并循环处理消息，直到连接断开。
* `Stop(ccci *ccprovider.ChaincodeContainerInfo) error`：停止链码。
