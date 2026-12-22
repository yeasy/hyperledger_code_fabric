#### Node Chaincode Platform

> 源码版本：Fabric 1.4 及更早版本

##### ValidateCodePackage

检查打包后的代码，内容为空时跳过。文件只能放在 src 或 META-INF 目录下，不能有可执行权限，并且必须包括 `src/package.json`，即链码根目录下的 `package.json` 文件。构建镜像和启动链码时分别执行 `npm install` 和 `npm start`，都需要该文件。

##### GetDeploymentPayload

将链码路径下的文件打包为 .tar.gz 数据，`node_modules` 和路径含 `.git` 的文件除外。

##### GenerateDockerfile

以 `chaincode.node.runtime` 指定的镜像（示例配置为 fabric-baseimage）为基础镜像，将 `binpackage.tar` 解压到 `/usr/local/src` 目录。链码实例化后，可以在容器的该目录下看到链码文件。

##### GenerateDockerBuild

在构建容器中执行以下命令安装依赖，并将链码源码和依赖库（node_modules）打包为 `binpackage.tar`。

```bash
cp -R /chaincode/input/src/. /chaincode/output && cd /chaincode/output && npm install --production
```
