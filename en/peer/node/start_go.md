### start.go

> Source version: Fabric 1.4 and earlier

Handles the `peer node start` command. The entry point is `func serve(args []string) error`, which initializes components such as the ledger and the chaincode runtime and starts the following gRPC services.

* The deliver service (core/peer/deliverevents.go) streams blocks and filtered blocks to clients.
* The chaincode service (core/chaincode.ChaincodeSupport) accepts registrations from chaincode containers. The two sides then communicate over that connection.
* The admin service (core/admin.ServerAdmin) reports the peer's status and reads and changes log levels. It accepts requests only from admins of the local MSP.
* The endorser service (core/endorser.Endorser) processes transaction proposals.
* The gossip service (gossip/service) spreads blocks, private data, and membership information among peers.

If `peer.discovery.enabled` is true, the peer also registers the discovery service, which clients use to query channel members, chaincode endorsers, and similar information.

The following diagram shows the overall flow. The three columns on the right show when each server is created and when it begins to serve requests. The peer server starts only after the system chaincodes are deployed and existing channels are restored.

![Startup steps of peer node start, and when the peer, chaincode, and operations servers start](../_images/peer_node_start.svg)

Earlier versions also had an eventHub service that listened separately on port 7053. It was removed in v1.3, and the deliver service now provides block events.

#### Reading and Caching the Configuration

`serve()` first checks the local MSP type, starts the operations service, and initializes ledger management.

It then calls `peer.CacheConfiguration()` to compute and cache the peer's address, and reads the peer endpoint and the gRPC server configuration.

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

#### Creating the gRPC Server and Registering Services

The main steps are shown below, without error handling.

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

Note the following points.

* The chaincode service has its own gRPC server. It listens on `peer.chaincodeListenAddress`, or on port 7052 if that is not set, and `startChaincodeServer()` starts it right away.
* The admin service shares `peerServer` with the other services by default. It gets its own server if the port in `peer.adminService.listenAddress` differs from the peer's listening port.
* `peer.Initialize()` restores the channels the peer has joined from the local ledgers and deploys the system chaincodes on each channel.

The deliver service supports the following methods.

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

The chaincode service supports the following method.

```go
type ChaincodeSupportServer interface {
	Register(ChaincodeSupport_RegisterServer) error
}
```

The admin service supports the following methods.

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

The endorser service supports the following method.

```go
type EndorserServer interface {
	ProcessProposal(context.Context, *SignedProposal) (*ProposalResponse, error)
}
```

The gossip service supports the following methods.

```go
type GossipServer interface {
	// GossipStream is the gRPC stream used for sending and receiving messages
	GossipStream(Gossip_GossipStreamServer) error
	// Ping is used to probe a remote peer's aliveness
	Ping(context.Context, *Empty) (*Empty, error)
}
```

#### Starting the gRPC Server

Finally, `serve()` starts `peerServer`, which listens on `peer.listenAddress` (`0.0.0.0:7051` in the sample configuration). It then blocks until the server exits or the process receives SIGINT or SIGTERM.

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

If `peer.profile.enabled` is true, an HTTP server for profiling is started before this step.
