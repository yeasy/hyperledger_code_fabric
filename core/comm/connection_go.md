### connection.go

> 源码版本：Fabric 1.4 及更早版本

提供建立 gRPC 连接和管理 TLS 证书的方法。

```go
func NewClientConnectionWithAddress(peerAddress string, block bool, tslEnabled bool,
	creds credentials.TransportCredentials, ka *KeepaliveOptions) (*grpc.ClientConn, error)
```

连接指定地址，由链码的 shim 包用于连接 Peer。参数 block 为 true 时，等待连接建立后再返回；ka 为空时，使用默认的心跳参数。

```go
func InitTLSForShim(key, certStr string) credentials.TransportCredentials
```

返回链码连接 Peer 所用的 TLS 凭证。客户端私钥和证书由参数传入（base64 编码），根证书从 `peer.tls.rootcert.file` 指定的文件读取。

```go
func GetCredentialSupport() *CredentialSupport
```

返回全局的 CredentialSupport 实例。它保存各通道的 TLS 根证书，`GetPeerCredentials()` 和 `GetDeliverServiceCredentials()` 分别返回连接其他 Peer 和 orderer 所用的 TLS 凭证。
