### start.go

> Source version: Fabric 1.4 and earlier

Handles the `peer node start` command.

The central function, `func serve(args []string) error`, starts the peer, primarily by starting the gRPC servers for EventsServer, chaincodesupport, admin, endorser, and gossip.

* The EventsServer service (events.producer.EventsServer) provides the Chat gRPC call.
* The ChaincodeSupport service (core.chaincode.ChaincodeSupport) provides methods such as Execute, Launch, Register, and Stop.
* The ServerAdmin service (core.ServerAdmin) provides methods such as GetStatus, StartServer, StopServer, GetModuleLogLevel, and SetModuleLogLevel.
* The Endorser service (core.endorser.Endorser) provides the ProcessProposal method.
* The GossipService service (gossip.service.GossipService) provides the NewConfigEventer, InitializeChannel, GetBlock, and AddPayload methods.

The startCmd\(\) method calls serve\(\).

The following diagram shows the overall flow.

![Overall flow of peer node start](../_images/peer_node_start.png)

#### Reading and Caching the Configuration

The peer first reads the configuration, builds a cache structure from the settings and computed values, and detects peer information. The core.peer package handles most of this work.

```go
    if err := peer.CacheConfiguration(); err != nil {
        return err
    }

    peerEndpoint, err := peer.GetPeerEndpoint()
    if err != nil {
        err = fmt.Errorf("Failed to get Peer Endpoint: %s", err)
        return err
    }
```

#### Creating the eventHub Service

The eventHub service listens on port 7053 and runs only on validating peers (VPs).

The `createEventHubServer` method performs the following steps.

The call to createEventHubServer\(\) creates the EventHub service. This is also a gRPC service and runs only on VPs.

```go
    lis, err = net.Listen("tcp", viper.GetString("peer.validator.events.address"))
    if err != nil {
        return nil, nil, fmt.Errorf("failed to listen: %v", err)
    }

    //TODO - do we need different SSL material for events ?
    var opts []grpc.ServerOption
    if comm.TLSEnabled() {
        creds, err := credentials.NewServerTLSFromFile(viper.GetString("peer.tls.cert.file"), viper.GetString("peer.tls.key.file"))
        if err != nil {
            return nil, nil, fmt.Errorf("Failed to generate credentials %v", err)
        }
        opts = []grpc.ServerOption{grpc.Creds(creds)}
    }

    grpcServer = grpc.NewServer(opts...)
    ehServer := producer.NewEventsServer(uint(viper.GetInt("peer.validator.events.buffersize")), viper.GetInt("peer.validator.events.timeout"))
    pb.RegisterEventsServer(grpcServer, ehServer)
```

The eventHub service supports the Chat method.

```golang
type EventsServer interface {
    // event chatting using Event
    Chat(Events_ChatServer) error
}
```

#### Creating the gRPC Server and Registering Services

The peer creates a gRPC server and registers services including deliver, chaincode, admin, endorser, and gossip. It also initializes and registers the chainless system chaincode and creates the genesis block.

```golang
grpcServer := grpc.NewServer(opts...)

pb.RegisterDeliverServer(peerServer.Server(), abServer)

registerChaincodeSupport(grpcServer)

logger.Debugf("Running peer")

// Register the Admin server
pb.RegisterAdminServer(grpcServer, core.NewAdminServer())

// Register the Endorser server
serverEndorser := endorser.NewEndorserServer()
pb.RegisterEndorserServer(grpcServer, serverEndorser)

// Initialize gossip component
bootstrap := viper.GetStringSlice("peer.gossip.bootstrap")
service.InitGossipService(peerEndpoint.Address, grpcServer, bootstrap...)
defer service.GetGossipService().Stop()
```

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

```golang
type ChaincodeSupportServer interface {
    Register(ChaincodeSupport_RegisterServer) error
}
```

The admin service supports the following methods.

```golang
type AdminServer interface {
    // Return the serve status.
    GetStatus(context.Context, *google_protobuf1.Empty) (*ServerStatus, error)
    StartServer(context.Context, *google_protobuf1.Empty) (*ServerStatus, error)
    StopServer(context.Context, *google_protobuf1.Empty) (*ServerStatus, error)
    GetModuleLogLevel(context.Context, *LogLevelRequest) (*LogLevelResponse, error)
    SetModuleLogLevel(context.Context, *LogLevelRequest) (*LogLevelResponse, error)
}
```

The endorser service supports the following method.

```golang
type EndorserServer interface {
    ProcessProposal(context.Context, *SignedProposal) (*ProposalResponse, error)
}
```

The gossip service supports the following methods.

```golang
type GossipServer interface {
    // GossipStream is the gRPC stream used for sending and receiving messages
    GossipStream(Gossip_GossipStreamServer) error
    // Ping is used to probe a remote peer's aliveness
    Ping(context.Context, *Empty) (*Empty, error)
}
```

#### Starting the gRPC Server and the eventHub Service

The peer then starts the gRPC server, which listens on port 7051.

```go
go func() {
        var grpcErr error
        if grpcErr = grpcServer.Serve(lis); grpcErr != nil {
            grpcErr = fmt.Errorf("grpc server exited with error: %s", grpcErr)
        } else {
            logger.Info("grpc server exited")
        }
        serve <- grpcErr
    }()
```

Next, it starts the eventHub service.

```go
if ehubGrpcServer != nil && ehubLis != nil {
        go ehubGrpcServer.Serve(ehubLis)
    }
```

Finally, if profiling is enabled, the peer also starts a profiling listener.
