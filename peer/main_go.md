## main.go

> 源码版本：Fabric 1.4 及更早版本

所有 `peer` 命令的入口。

`main()` 设置环境变量前缀 `CORE_`，调用 `mainCmd.AddCommand()` 注册 5 个子命令，最后调用 `mainCmd.Execute()` 执行用户输入的命令。各子命令的处理在对应子包中：

* version：查看版本信息；
* node：管理 Peer 节点；
* chaincode：链码（chaincode）操作；
* logging：查看和修改日志级别，对应 clilogging 包；
* channel：通道操作。

例如，Peer 的 Docker 镜像默认执行 `peer node start`，进入 node 子包。

除 version 外，各子命令执行前都会通过 cobra 的 `PersistentPreRun` 调用 `common.InitCmd()`，准备执行环境：

* `InitConfig()`：查找并读取 `core.yaml`。环境变量和命令行选项可以覆盖其中的配置；
* 根据环境变量 `FABRIC_LOGGING_SPEC` 和 `FABRIC_LOGGING_FORMAT` 初始化日志；
* `InitCrypto()`：读取 MSP 文件和 BCCSP 配置，初始化本地 MSP。

MSP 目录由 `peer.mspConfigPath` 指定，相对路径以 `core.yaml` 所在目录为基准，示例配置为 `msp`。MSP ID 由 `peer.localMspId` 指定，示例配置为 `SampleOrg`。

### MSP 初始化

下图列出 MSP 目录中各项内容读入后对应的 MSPConfig 字段。私钥不写入配置，由 BCCSP 按签名证书查找。

![MSP 目录中的文件与 MSPConfig 字段的对应关系](_images/mspconfig.svg)

由 `peer/common/common.go` 中的 `InitCrypto()` 完成，主要代码如下（省略目录和 MSP ID 检查）。

```go
func InitCrypto(mspMgrConfigDir, localMSPID, localMSPType string) error {
    var err error
    // ...

    // Init the BCCSP
    SetBCCSPKeystorePath()
    var bccspConfig *factory.FactoryOpts
    err = viperutil.EnhancedExactUnmarshalKey("peer.BCCSP", &bccspConfig)
    if err != nil {
        return errors.WithMessage(err, "could not parse YAML config")
    }

    err = mspmgmt.LoadLocalMspWithType(mspMgrConfigDir, bccspConfig, localMSPID, localMSPType)
    if err != nil {
        return errors.WithMessage(err, fmt.Sprintf("error when setting up MSP of type %s from directory %s", localMSPType, mspMgrConfigDir))
    }

    return nil
}
```

BCCSP 配置从 `peer.BCCSP` 中读取，示例配置如下（省略 PKCS11 部分）。

```yaml
BCCSP:
    Default: SW
    SW:
        # TODO: The default Hash and Security level needs refactoring to be
        # fully configurable. Changing these defaults requires coordination
        # SHA2 is hardcoded in several places, not only BCCSP
        Hash: SHA2
        Security: 256
        # Location of Key Store
        FileKeyStore:
            # If "", defaults to 'mspConfigPath'/keystore
            KeyStore:
```

`msp/mgmt/mgmt.go` 中的 `LoadLocalMspWithType()` 分两步加载 MSP：

* 读取配置。MSP 类型为默认的 `bccsp` 时，最终调用 `msp/configbuilder.go` 中的 `getMspConfig()`，读入签名证书、CA 证书、管理员证书、证书撤销列表和 TLS CA 证书等 PEM 文件，并从 `config.yaml` 中读取组织单元（OU）和 NodeOUs 配置。私钥不在这一步读取，而是由 BCCSP 根据证书公钥从密钥库中查找；
* 初始化 MSP。`GetLocalMSP()` 创建 `bccspmsp` 对象，并在外面包一层缓存；`Setup()`（`msp/mspimpl.go`）再把上一步得到的配置写入该对象。
