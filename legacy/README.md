# 1.4 及更早版本的源码笔记

> 源码版本：Fabric 1.4 及更早版本

这部分收录按包和文件整理的旧版笔记，仅供查阅历史实现。

Fabric 从 2.0 起多次调整目录结构，许多文件已经移动、改名或删除。阅读当前版本的源码时，请从[整体结构](../overview.md)和[核心过程](../process/README.md)开始。完整的 1.4 版内容见 [`v1.4` 分支](https://github.com/yeasy/hyperledger_code_fabric/tree/v1.4)。

常见目录的变化如下：

| 1.4 版的位置 | v3.1.5 的位置 |
|---|---|
| `bccsp` | `fabric-lib-go` 仓库的 `bccsp` |
| `common/flogging`、`common/metrics` | `fabric-lib-go` 仓库的 `common` |
| `common/localmsp` | 已移除，由 `msp` 直接提供签名身份 |
| `common/tools` | `internal` 和 `cmd`；`protolator` 移到 `fabric-config` 仓库，`idemixgen` 移到 `IBM/idemix` 仓库 |
| `core/chaincode/shim` | `fabric-chaincode-go` 仓库 |
| `core/comm` | `internal/pkg/comm` |
| `examples` | 已移除，示例见 `fabric-samples` 仓库 |
| `idemix` | `IBM/idemix` 仓库 |
| `orderer/consensus/kafka`、`orderer/consensus/solo`、`token` | 已移除 |
| `peer` | `internal/peer` 和 `cmd/peer` |
| `protos` | `fabric-protos` 仓库，生成的 Go 代码位于 `fabric-protos-go-apiv2` 仓库；辅助函数位于 `protoutil` |
