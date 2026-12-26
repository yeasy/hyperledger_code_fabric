## 打包和安装链码

> 源码版本：Fabric v3.1.5

链码生命周期由系统链码 `_lifecycle` 管理，分为打包、安装、批准和提交四步。**安装只把链码包保存到一个 Peer 上，不会使链码在通道中生效。**

下图列出每一步的作用范围，以及结果写在哪里。

![链码生命周期各步的作用范围](_images/chaincode_lifecycle.svg)

本章分析前两步，后两步见 [批准和提交链码定义](cc_instantiate.md)。

### 打包

以下示例使用 `fabric-samples` 中的 [asset-transfer-basic Go 链码](https://github.com/hyperledger/fabric-samples/tree/main/asset-transfer-basic/chaincode-go)。在该仓库根目录下执行：

```bash
peer lifecycle chaincode package basic.tar.gz --path ./asset-transfer-basic/chaincode-go --lang golang --label basic_1.0
```

`internal/peer/lifecycle/chaincode/package.go#Packager.Package()` 在本地生成链码包，不需要连接 Peer。链码包包含两个文件：

* `metadata.json`：链码的路径、类型和标签（label）；
* `code.tar.gz`：链码源码。

链码作为外部服务运行时，需自行制作类型为 `ccaas` 的链码包，不含源码。使用内置的 `ccaas_builder` 时，最小的 `code.tar.gz` 只需包含 `connection.json`。需要 [CouchDB 索引](ledger.md)时，把 `META-INF/statedb` 目录一同打包。

链码包的 ID 由标签和链码包的 SHA-256 哈希组成，格式为 `标签:哈希`。**各组织的链码包可以不同**，例如使用不同的外部服务地址。

### 安装

每个需要背书的 Peer 都要安装链码包：

```bash
peer lifecycle chaincode install basic.tar.gz
```

#### 客户端发送请求

`internal/peer/lifecycle/chaincode/install.go#Installer.Install()` 读取链码包，构造对 `_lifecycle` 的调用，函数名为 `InstallChaincode`。提案签名后发给目标 Peer。

安装请求没有指定通道，也不经过排序服务。

#### Peer 处理请求

`core/chaincode/lifecycle/scc.go#SCC.Invoke()` 检查请求者的权限，默认要求是本组织的管理员。随后，`core/chaincode/lifecycle/lifecycle.go#ExternalFunctions.InstallChaincode()` 完成安装：

1. 解析链码包，确认格式正确。
2. `core/chaincode/persistence/persistence.go#Store.Save()` 把链码包保存到本地文件系统。
3. 构建链码，过程见 [链码启动过程](chaincode_start.md#构建链码)。构建失败时删除链码包，返回错误。
4. 通知生命周期缓存。如果本组织已经批准使用该链码包的定义，且定义已提交，就立即启动链码。

安装成功后返回链码包 ID，批准链码定义时需要使用它。

构建可能需要下载依赖，时间较长。安装的时限取 `chaincode.installTimeout` 和 `chaincode.executetimeout` 中较大的一个，前者的示例值为 300 秒。

### 查询

* `peer lifecycle chaincode queryinstalled` 列出已安装的链码包，以及引用它们的通道；
* `peer lifecycle chaincode getinstalledpackage` 下载已安装的链码包；
* `peer lifecycle chaincode calculatepackageid` 在本地计算链码包 ID。

### 与早期版本的差异

* **v2.5：** 过程相同，但保留了旧命令 `peer chaincode install`。
* **v1.4：** 由系统链码 `lscc` 处理，安装时指定链码名称和版本，安装后不会构建链码。

从 v3.0 起，Peer 不再部署 `lscc`，旧的安装命令也已移除。

v1.4 的完整分析见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/process/cc_install.md)。
