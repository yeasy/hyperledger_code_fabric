### connection.go

> Source version: Fabric 1.4 and earlier

Provides functions for creating gRPC connections and managing TLS certificates.

```go
func NewClientConnectionWithAddress(peerAddress string, block bool, tslEnabled bool,
	creds credentials.TransportCredentials, ka *KeepaliveOptions) (*grpc.ClientConn, error)
```

Connects to the given address. The chaincode shim package uses it to connect to the peer. If block is true, the function waits until the connection is up before it returns. If ka is nil, it uses the default keepalive parameters.

```go
func InitTLSForShim(key, certStr string) credentials.TransportCredentials
```

Returns the TLS credentials that chaincode uses to connect to the peer. The client private key and certificate are passed in as base64-encoded arguments. The root certificate is read from the file set by `peer.tls.rootcert.file`.

```go
func GetCredentialSupport() *CredentialSupport
```

Returns the global CredentialSupport instance, which holds the TLS root certificates of each channel. `GetPeerCredentials()` and `GetDeliverServiceCredentials()` return the TLS credentials for connecting to other peers and to orderers.
