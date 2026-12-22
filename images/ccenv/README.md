## ccenv

> 源码版本：Fabric 1.4 及更早版本

定义链码的构建环境镜像 fabric-ccenv，用于编译 Go 链码和安装 Node.js 链码的依赖。

Dockerfile.in 文件的内容为：

```dockerfile
FROM _BASE_NS_/fabric-baseimage:_BASE_TAG_
RUN npm install -g npm@latest-6
COPY payload/chaintool payload/protoc-gen-go /usr/local/bin/
ADD payload/goshim.tar.bz2 $GOPATH/src/
RUN mkdir -p /chaincode/input /chaincode/output
```
