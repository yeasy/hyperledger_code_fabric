# images

> 源码版本：Fabric v3.1.5

`images` 目录包含各 Docker 镜像的 Dockerfile。执行 `make docker` 构建以下镜像：

| 镜像 | 用途 |
|---|---|
| `fabric-peer` | Peer 节点，内置 `ccaas_builder` |
| `fabric-orderer` | 排序节点 |
| `fabric-ccenv` | 编译 Go 链码 |
| `fabric-baseos` | 运行 Go 链码 |

`fabric-peer` 和 `fabric-orderer` 采用多阶段构建，先编译程序，再复制到只含运行环境的镜像中。配置文件位于 `/etc/hyperledger/fabric`，数据位于 `/var/hyperledger`。

Java 和 Node.js 链码使用的 `fabric-javaenv` 和 `fabric-nodeenv` 镜像，分别由 [fabric-chaincode-java](https://github.com/hyperledger/fabric-chaincode-java) 和 [fabric-chaincode-node](https://github.com/hyperledger/fabric-chaincode-node) 仓库构建。

从 v3.0 起，不再发布 `fabric-tools` 镜像，应直接使用发布包中的命令行程序。`images/tools` 目录仍然保留，但不在 `make docker` 的构建范围内。

1.4 及更早版本的说明见 [附录](../legacy/README.md)。
