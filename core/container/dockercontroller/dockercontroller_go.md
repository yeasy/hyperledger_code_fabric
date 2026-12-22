#### dockercontroller.go

> 源码版本：Fabric 1.4 及更早版本

DockerVM 结构实现 VM 接口，通过 Docker 守护进程管理链码容器。

```go
type DockerVM struct {
	getClientFnc getClient
	PeerID       string
	NetworkID    string
	BuildMetrics *BuildMetrics
}
```

支持的方法包括：

* Start：先删除同名的旧容器，再创建并启动新容器。如果镜像不存在，先构建镜像。启动前把 TLS 证书等文件上传到容器。
* Stop：依次停止、强制终止并删除容器，后两步可以通过参数跳过。镜像会保留。
* Wait：等待容器退出，返回退出码。
* HealthCheck：检查能否连接 Docker 守护进程。

容器名称的格式为“网络 ID-Peer ID-链码名称-版本”。镜像名称在此基础上加上其 SHA-256 哈希值，并转为小写。容器的资源限制等选项从 core.yaml 的 `vm.docker.hostConfig` 读取。
