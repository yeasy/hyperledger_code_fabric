#### dockerutil.go

> 源码版本：Fabric 1.4 及更早版本

* NewDockerClient：根据 `vm.endpoint` 和 `vm.docker.tls` 配置，创建 Docker 客户端。
* GetDockerfileFromConfig：读取指定的镜像配置，并替换其中的 $(DOCKER\_NS)、$(ARCH) 等变量。
