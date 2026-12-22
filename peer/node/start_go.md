### start.go

> 源码版本：Fabric 1.4 及更早版本

负责 `peer node start` 命令，入口是 `func serve(args []string) error`。该函数初始化账本、链码（chaincode）运行环境等组件，并启动以下 gRPC 服务：

* deliver 服务（core/peer/deliverevents.go）：向客户端推送区块和过滤后的区块。
* chaincode 服务（core/chaincode.ChaincodeSupport）：接受链码容器的注册，之后双方通过该连接交互。
* admin 服务（core/admin.ServerAdmin）：查询节点状态，查看和修改日志级别。只接受本地 MSP 管理员的请求。
* endorser 服务（core/endorser.Endorser）：处理交易提案。
* gossip 服务（gossip/service）：在 Peer 之间传播区块、私有数据和成员信息。

如果 `peer.discovery.enabled` 为 true，还会注册 discovery 服务，供客户端查询通道成员、链码背书节点等信息。

整体流程如下图所示，右侧三列标出各服务何时创建、何时开始处理请求。Peer 服务要等系统链码部署完、已有通道恢复后才启动。

![peer node start 的启动步骤，以及 Peer、链码、运维三个服务的启动时机](../_images/peer_node_start.svg)

早期版本另有 eventHub 服务，单独监听 7053 端口，已在 v1.3 中移除，区块事件改由 deliver 服务提供。

#### 配置读取和缓存

`serve()` 首先检查本地 MSP 类型，启动运维（operations）服务，并初始化账本管理模块。

随后调用 `peer.CacheConfiguration()`，根据配置计算 Peer 地址并缓存，再读取节点信息和 gRPC 服务配置。

```go
	if err := peer.CacheConfiguration(); err != nil {
		return err
	}

	peerEndpoint, err := peer.GetPeerEndpoint()
	if err != nil {
		err = fmt.Errorf("Failed to get Peer Endpoint: %s", err)
		return err
	}
	// ...
	listenAddr := viper.GetString("peer.listenAddress")
	serverConfig, err := peer.GetServerConfig()
```

#### 创建和注册 gRPC 服务

以下为主要步骤，省略了错误处理。

```go
peerServer, err := peer.NewPeerServer(listenAddr, serverConfig)

abServer := peer.NewDeliverEventsServer(mutualTLS, policyCheckerProvider, &peer.DeliverChainManager{}, metricsProvider)
pb.RegisterDeliverServer(peerServer.Server(), abServer)

// Initialize chaincode service
chaincodeSupport, ccp, sccp, packageProvider := startChaincodeServer(peerHost, aclProvider, pr, opsSystem)

// Start the Admin server
startAdminServer(listenAddr, peerServer.Server(), serverConfig)

serverEndorser := endorser.NewEndorserServer(privDataDist, endorserSupport, pr, metricsProvider)

// Initialize gossip component
err = initGossipService(policyMgr, metricsProvider, peerServer, serializedIdentity, peerEndpoint.Address)
defer service.GetGossipService().Stop()

// deploy system chaincodes
sccp.DeploySysCCs("", ccp)

// this brings up all the channels
peer.Initialize(func(cid string) {
	sccp.DeploySysCCs(cid, ccp)
	// ...
}, ccp, sccp, txvalidator.MapBasedPluginMapper(validationPluginsByName),
	pr, deployedCCInfoProvider, membershipInfoProvider, metricsProvider)

auth := authHandler.ChainFilters(serverEndorser, authFilters...)
pb.RegisterEndorserServer(peerServer.Server(), auth)
```

其中：

* chaincode 服务使用独立的 gRPC 服务器，监听 `peer.chaincodeListenAddress`，未配置时使用 7052 端口，并在 `startChaincodeServer()` 中直接启动；
* admin 服务默认与其他服务共用 `peerServer`。如果 `peer.adminService.listenAddress` 的端口与 Peer 监听端口不同，则使用独立的服务器；
* `peer.Initialize()` 从本地账本恢复已加入的通道，并在每个通道上部署系统链码。

deliver 服务支持的方法为

```go
type DeliverServer interface {
	// deliver first requires an Envelope of type ab.DELIVER_SEEK_INFO with Payload data as a marshaled orderer.SeekInfo message,
	// then a stream of block replies is received.
	Deliver(Deliver_DeliverServer) error
	// deliver first requires an Envelope of type ab.DELIVER_SEEK_INFO with Payload data as a marshaled orderer.SeekInfo message,
	// then a stream of **filtered** block replies is received.
	DeliverFiltered(Deliver_DeliverFilteredServer) error
}
```

chaincode 服务支持的方法为

```go
type ChaincodeSupportServer interface {
	Register(ChaincodeSupport_RegisterServer) error
}
```

admin 服务支持的方法为

```go
type AdminServer interface {
	GetStatus(context.Context, *common.Envelope) (*ServerStatus, error)
	StartServer(context.Context, *common.Envelope) (*ServerStatus, error)
	GetModuleLogLevel(context.Context, *common.Envelope) (*LogLevelResponse, error)
	SetModuleLogLevel(context.Context, *common.Envelope) (*LogLevelResponse, error)
	RevertLogLevels(context.Context, *common.Envelope) (*empty.Empty, error)
	GetLogSpec(context.Context, *common.Envelope) (*LogSpecResponse, error)
	SetLogSpec(context.Context, *common.Envelope) (*LogSpecResponse, error)
}
```

endorser 服务支持的方法为

```go
type EndorserServer interface {
	ProcessProposal(context.Context, *SignedProposal) (*ProposalResponse, error)
}
```

gossip 服务支持的方法为

```go
type GossipServer interface {
	// GossipStream is the gRPC stream used for sending and receiving messages
	GossipStream(Gossip_GossipStreamServer) error
	// Ping is used to probe a remote peer's aliveness
	Ping(context.Context, *Empty) (*Empty, error)
}
```

#### 启动 gRPC 服务

最后启动 `peerServer`，监听 `peer.listenAddress`（示例配置为 `0.0.0.0:7051`），并一直阻塞到服务退出，或收到 SIGINT、SIGTERM 信号。

```go
	go func() {
		var grpcErr error
		if grpcErr = peerServer.Start(); grpcErr != nil {
			grpcErr = fmt.Errorf("grpc server exited with error: %s", grpcErr)
		}
		serve <- grpcErr
	}()

	// Block until grpc server exits
	return <-serve
```

如果 `peer.profile.enabled` 为 true，在此之前还会启动用于性能分析（profiling）的 HTTP 服务。
