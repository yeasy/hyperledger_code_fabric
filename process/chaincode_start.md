## 链码启动过程

> 源码版本：Fabric v3.1.5

链码运行在独立的进程中，通过 gRPC 流与 Peer 通信。**Peer 既可以启动链码，也可以连接已经运行的链码服务。**

两种方式的区别在于由谁发起连接，如下图中的蓝色箭头所示。

![Peer 与链码建立连接的两种方式](_images/chaincode_start.svg)

### 链码的结构

链码实现 `Init()` 和 `Invoke()` 两个方法，在 `main()` 中调用 shim 包的 `Start` 函数：

```go
package main

import (
	"log"

	"github.com/hyperledger/fabric-chaincode-go/v2/shim"
	"github.com/hyperledger/fabric-protos-go-apiv2/peer"
)

type DemoChaincode struct{}

func (c *DemoChaincode) Init(stub shim.ChaincodeStubInterface) *peer.Response {
	return shim.Success(nil)
}

func (c *DemoChaincode) Invoke(stub shim.ChaincodeStubInterface) *peer.Response {
	value, err := stub.GetState("key")
	if err != nil {
		return shim.Error(err.Error())
	}
	return shim.Success(value)
}

func main() {
	if err := shim.Start(&DemoChaincode{}); err != nil {
		log.Fatal(err)
	}
}
```

链码接口位于独立的仓库 `fabric-chaincode-go`。实际开发通常使用 `fabric-contract-api-go`，它在上述接口之上封装了交易函数。

### 启动的时机

以下情况会启动链码：

* **满足启动条件时，包括 Peer 重启后。** 链码定义已提交、本组织已批准、链码包已安装，三者齐备时，`core/chaincode/lifecycle/cache.go#Cache` 把链码加入队列，由 `core/chaincode/lifecycle/custodian.go#ChaincodeCustodian.Work()` 在后台启动。
* **收到交易时。** 链码尚未运行，则由 `core/chaincode/chaincode_support.go#ChaincodeSupport.Launch()` 启动，交易等待启动完成。

多笔交易同时到达时，只启动一次，其余交易等待同一个结果。

### 构建链码

`core/chaincode/runtime_launcher.go#RuntimeLauncher.Launch()` 先构建链码，再根据结果决定连接方式。已经构建过的链码不会重复构建。

`core/container/container.go#Router.Build()` 依次尝试两种方式：

1. **外部构建器。** `core/container/externalbuilder/externalbuilder.go#Detector.Build()` 按配置顺序运行各构建器的 `detect` 程序，由第一个返回成功的构建器执行 `build` 和 `release`。
2. **Docker。** 没有匹配的外部构建器时，`core/container/dockercontroller/dockercontroller.go#DockerVM.Build()` 构建链码镜像。

### 建立连接

#### Peer 启动链码

默认情况下，Peer 启动链码容器，由链码主动连接 Peer：

1. `DockerVM.Start()` 创建容器，通过启动参数和环境变量传入 Peer 地址和链码包 ID。启用 TLS 时，还会放入为该链码签发的客户端证书。
2. 链码中的 `shim.Start` 函数读取配置，连接 Peer 的链码服务。

链码由外部构建器构建，且构建器没有输出 `connection.json` 时，由该构建器的 `run` 程序代替 Docker 启动链码。

#### 链码作为外部服务

链码也可以作为服务独立运行（Chaincode as a Service，CCaaS）。外部构建器在 `release` 阶段输出 `connection.json`，其中包含链码服务的地址和 TLS 配置。`core/chaincode/extcc/extcc_handler.go#ExternalChaincodeRuntime.Stream()` 据此主动连接链码。

**采用这种方式时，Peer 不需要访问 Docker**，链码的启动、升级和监控由运维人员负责，适合 Kubernetes 等环境。Fabric 自带的 `ccaas_builder` 支持该方式。

### 注册

无论由哪一方发起连接，之后的过程都相同，由 `core/chaincode/handler.go#Handler` 处理：

1. 链码发送 `REGISTER`，携带链码包 ID。
2. `HandleRegister()` 登记该链码，返回 `REGISTERED`。同一个链码包 ID 不能重复注册。
3. Peer 发送 `READY`，其中包含批量读写的参数。
4. 链码可以开始处理交易，过程见 [链码执行过程](peer_callChaincode.md)。

启动时间（包括构建）不能超过 `chaincode.startuptimeout`，示例值为 300 秒。连接断开后，Peer 注销该链码，下一笔交易到达时重新启动。

### 系统链码

`_lifecycle`、`cscc` 和 `qscc` 是系统链码，在 Peer 进程内运行。`core/scc/scc.go#DeploySysCC()` 用内存中的通道代替 gRPC 流，其余过程与用户链码相同。

### 与早期版本的差异

* **v2.5：** 启动过程相同，`READY` 消息中没有批量读写参数。
* **v1.4：** 除开发模式外，只能由 Peer 通过 Docker 启动用户链码，不支持外部构建器和外部链码服务。

v1.4 的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/chaincode_start.md)。
