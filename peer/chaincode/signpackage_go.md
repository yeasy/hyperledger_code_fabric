### signpackage.go

> 源码版本：Fabric 1.4 及更早版本

响应 `peer chaincode signpackage` 命令，为已有的链码打包文件添加签名。输入文件必须由 `peer chaincode package -s` 生成。

例如

```bash
peer chaincode signpackage <inputpackage> <outputpackage>
```

处理函数 `signpackage()` 先调用 `InitCmdFactory()` 初始化 Signer 等结构，之后主要过程如下：

* 读取输入文件，调用 `UnmarshalEnvelopeOrPanic()` 解码为 Envelope 结构；
* 调用 `SignExistingPackage()`，追加本地身份的签名；
* 编码后写入输出文件。
