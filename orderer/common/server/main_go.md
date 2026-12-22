#### main.go

> 源码版本：Fabric 1.4 及更早版本

Orderer 启动后，main 方法会调用这里的 `Main()` 方法。

```go
// Main is the entry point of orderer process
func Main() {
	fullCmd := kingpin.MustParse(app.Parse(os.Args[1:]))

	// "version" command
	if fullCmd == version.FullCommand() {
		fmt.Println(metadata.GetVersionInfo())
		return
	}

	conf, err := localconfig.Load()
	if err != nil {
		logger.Error("failed to parse config: ", err)
		os.Exit(1)
	}
	initializeLogging()
	initializeLocalMsp(conf)

	prettyPrintStruct(conf)
	Start(fullCmd, conf)
}
```

整体流程如下图所示。Registrar 恢复账本中已有的通道，最后启动系统通道，之后排序节点才注册服务并处理请求。

![排序节点的启动过程：取得创世区块、创建账本和 gRPC 服务、初始化通道、开始处理请求](../../_images/orderer_common_server_Start.svg)

其中：

* localconfig.Load()：从本地配置文件和环境变量中读取配置信息，见 [config.go](../localconfig/config_go.md)。
* initializeLogging()：根据环境变量 FABRIC_LOGGING_SPEC 和 FABRIC_LOGGING_FORMAT 配置日志。
* initializeLocalMsp(conf)：根据 orderer.yaml 中的 LocalMSPDir、LocalMSPID 和 BCCSP 配置，加载本地 MSP。
* Start()：完成启动后的核心工作。

##### Start()

主要步骤如下：

1. 取得系统通道的创世区块，通常为创世区块。GenesisMethod 为 file 时，从 GenesisFile 指定的文件读取；为 provisional 时，根据 GenesisProfile 现场生成。
2. 启动运维服务，提供监控指标和健康检查等接口。
3. 调用 [createLedgerFactory()](util_go.md) 创建账本工厂，并创建本地签名者。
4. 调用 initializeGrpcServer()，监听 ListenAddress 和 ListenPort 指定的地址，创建 gRPC 服务器。
5. 如果共识类型为 etcdraft，则准备集群通信，并在需要时从其他排序节点补齐通道账本。
6. 调用 initializeMultichannelRegistrar() 初始化通道。
7. 调用 [NewServer()](server_go.md) 创建 Broadcast 和 Deliver 请求的处理句柄。
8. 注册 AtomicBroadcast 服务并启动 gRPC 服务器，开始处理请求。

##### initializeMultichannelRegistrar

创建并初始化 [multichannel.Registrar](../multichannel/registrar_go.md) 结构，它是访问和控制各通道的核心结构。

* 如果账本中没有任何通道，则将创世区块写入系统通道的账本。
* 调用 multichannel.NewRegistrar() 创建 Registrar。
* 创建各共识模块（Consenter）。solo 和 kafka 总会创建，etcdraft 仅在系统通道采用该共识类型时创建。
* 调用 Registrar 的 Initialize() 方法，恢复账本中已有的通道。
