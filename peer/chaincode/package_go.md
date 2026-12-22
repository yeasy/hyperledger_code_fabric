### package.go

> 源码版本：Fabric 1.4 及更早版本

响应 `peer chaincode package` 命令，将链码打包到本地文件，供 `peer chaincode install` 安装。

例如

```bash
peer chaincode package -n test_cc -p github.com/hyperledger/fabric/examples/chaincode/go/example02/cmd -v 1.0 -s -S test_cc_1.0.pkg
```

处理函数 `chaincodePackage()` 先调用 `InitCmdFactory()` 初始化 Signer 等结构，之后主要过程如下：

* 根据命令参数，生成 ChaincodeSpec 和包括代码的 ChaincodeDeploymentSpec（CDS）。
* 如果指定了 `-s`，将 CDS 和实例化策略封装为 SignedChaincodeDeploymentSpec，再放入信封（Envelope）结构。实例化策略由 `-i` 指定，默认要求本组织管理员签名。同时指定 `-S` 时，还会添加本地身份的签名。
* 将结果写入指定的文件。未指定 `-s` 时，写入的是 CDS 本身。
