### platforms

> 源码版本：Fabric 1.4 及更早版本

负责检查和打包不同语言的链码，并为其生成 Docker 镜像。支持 car、golang、node 和 java 四种类型，它们都实现了 Platform 接口。

```go
type Platform interface {
	Name() string
	ValidatePath(path string) error
	ValidateCodePackage(code []byte) error
	GetDeploymentPayload(path string) ([]byte, error)
	GenerateDockerfile() (string, error)
	GenerateDockerBuild(path string, code []byte, tw *tar.Writer) error
	GetMetadataProvider(code []byte) MetadataProvider
}
```

ValidatePath 和 GetDeploymentPayload 由客户端在打包链码时调用，GenerateDockerfile 和 GenerateDockerBuild 由 Peer 在构建链码镜像时调用。

* ValidatePath：检查链码路径是否有效。
* ValidateCodePackage：检查打包后的代码，例如文件路径和权限是否合法。
* GetDeploymentPayload：将链码路径下的源码打包，返回打包后的数据。
* GenerateDockerfile：生成链码镜像的 Dockerfile，其基础镜像由 core.yaml 中的 `chaincode.<语言>.runtime` 指定。示例配置中，golang 和 car 使用 fabric-baseos，node 使用 fabric-baseimage，java 使用 fabric-javaenv。
* GenerateDockerBuild：在构建容器中编译链码或安装依赖，将结果写入 binpackage.tar。例如，golang 链码执行 `go build`，node 链码执行 `npm install`。java 的构建容器使用 fabric-javaenv，其他类型使用 `chaincode.builder` 指定的镜像，示例配置为 fabric-ccenv。
* GetMetadataProvider：返回读取链码包中元数据（如 CouchDB 索引）的对象。
