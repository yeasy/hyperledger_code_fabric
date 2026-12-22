### install.go

> 源码版本：Fabric 1.4 及更早版本

响应 `peer chaincode install` 命令，把链码安装包发送给指定的 Peer。Peer 将其保存在 `peer.fileSystemPath` 下的 chaincodes 目录中，默认为 `/var/hyperledger/production/chaincodes/`，文件名为 `name.version`。

例如

```bash
peer chaincode install -n test_cc -p github.com/hyperledger/fabric/examples/chaincode/go/example02/cmd -v 1.0
```

#### installCmd

创建 `peer chaincode install` 命令，其处理函数为 `chaincodeInstall()`。

#### chaincodeInstall

安装包有两种来源：根据命令参数从本地源码生成，或者读取命令行指定的打包文件（ccpackfile）。

整体流程如下：

* 调用 `InitCmdFactory()`，初始化 EndorserClient、Signer 等结构；
* 如果没有指定打包文件，根据命令参数生成 ChaincodeSpec（CS），再打包本地源码，得到 ChaincodeDeploymentSpec（CDS）；
* 如果指定了打包文件，从中读取 CDS 或带签名的信封（Envelope），并检查链码名称和版本与命令参数一致；
* 调用 `install()`，创建安装提案并签名，通过 EndorserClient 发送给 Peer，再检查应答状态。一次只能安装到一个 Peer。

整体流程如下图所示。安装只把链码包写入目标 Peer 的本地文件系统，不经过排序节点。

![peer chaincode install 的执行过程：取得链码包、发送提案、写入本地文件系统](../_images/peer_chaincode_install.svg)

#### 生成 ChaincodeDeploymentSpec 结构

安装请求中有两层 ChaincodeSpec，如下图所示：外层指明调用系统链码 lscc，内层描述要安装的链码。

![安装请求中的 ChaincodeInvocationSpec 与 ChaincodeDeploymentSpec](../_images/proto-peer-chaincode.svg)

其中，CodePackage 字段是 .tar.gz 格式的二进制数据，包括链码源码及其依赖的包。

#### 创建安装提案

`install()` 从 Signer 获取序列化的签名身份 creator，然后创建提案。

```go
prop, _, err := utils.CreateInstallProposalFromCDS(msg, creator)
```

实际调用的是 protos/utils/proputils.go 中的 `createProposalFromCDS()` 方法。它创建一个调用系统链码 lscc 的 ChaincodeInvocationSpec，参数为 install 和序列化的安装包，再基于它创建提案。提案的交易 ID 是随机数（nonce）与 creator 拼接后的 SHA-256 哈希值。
