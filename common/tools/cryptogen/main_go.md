#### main.go

> 源码版本：Fabric 1.4 及更早版本

cryptogen 支持以下命令：

| 命令 | 作用 |
| --- | --- |
| `generate` | 生成密钥和证书，写入 `--output` 指定的目录（默认为 crypto-config） |
| `extend` | 为 `--input` 目录中的已有网络补充生成新增组织、节点和用户的密钥和证书 |
| `showtemplate` | 打印默认的配置模板 |
| `version` | 打印版本信息 |

`generate` 和 `extend` 通过 `--config` 指定配置文件，未指定时使用默认配置。

##### generate

generate() 方法的过程如下：

* 调用 getConfig() 读取指定的配置文件或默认配置。
* 对每个 Peer 组织，依次调用 renderOrgSpec() 和 generatePeerOrg()。
* 对每个 Orderer 组织，依次调用 renderOrgSpec() 和 generateOrdererOrg()。

renderOrgSpec() 根据模板确定组织内各节点和 CA 的主机名、证书通用名称（CN）和 SAN。

##### Peer 组织

generatePeerOrg() 为每个 Peer 组织生成如下目录结构，密钥均采用 ECDSA P-256 算法。

```text
peerOrganizations
└── org1.example.com
    ├── ca                        # 组织 CA 的自签名根证书和私钥
    ├── tlsca                     # TLS CA 的自签名根证书和私钥
    ├── msp                       # 组织的 MSP，不含私钥
    │   ├── admincerts            # 组织管理员的证书
    │   ├── cacerts               # 组织 CA 的根证书
    │   └── tlscacerts            # TLS CA 的根证书
    ├── peers
    │   └── peer0.org1.example.com
    │       ├── msp
    │       │   ├── admincerts    # 组织管理员的证书
    │       │   ├── cacerts       # 组织 CA 的根证书
    │       │   ├── keystore      # 节点的签名私钥
    │       │   ├── signcerts     # 节点的身份证书，由组织 CA 签发
    │       │   └── tlscacerts    # TLS CA 的根证书
    │       └── tls
    │           ├── ca.crt        # TLS CA 的根证书
    │           ├── server.crt    # 节点的 TLS 证书，由 TLS CA 签发
    │           └── server.key    # 节点的 TLS 私钥
    └── users
        ├── Admin@org1.example.com
        └── User1@org1.example.com
```

用户目录的结构与节点目录相同，但 admincerts 中存放用户自己的证书，TLS 证书和私钥分别为 client.crt 和 client.key。

如果启用了 EnableNodeOUs，则 admincerts 目录为空，msp 目录下会增加 config.yaml 文件，通过证书中的 OU 区分 client、peer、admin 和 orderer 身份。

组织的 MSP 由 GenerateVerifyingMSP() 生成，节点和用户的 msp、tls 目录由 generateNodes() 调用 GenerateLocalMSP() 生成。

##### Orderer 组织

生成过程与 Peer 组织类似，结果写入 ordererOrganizations 目录。节点位于 orderers 子目录，用户只有 Admin。
