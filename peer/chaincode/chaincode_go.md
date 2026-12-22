### chaincode.go

> 源码版本：Fabric 1.4 及更早版本

初始化和注册 chaincode 子命令。

#### Cmd(cf \*ChaincodeCmdFactory) \*cobra.Command

注册 chaincode 的子命令，包括 install、instantiate、invoke、list、package、query、signpackage 和 upgrade。peer/main.go 注册 chaincode 命令时调用此函数。

#### init()

调用 `resetFlags()` 定义子命令的参数标志及默认值，例如 `-l` 默认为 golang，`-c` 默认为 {}。参数值保存在本文件的全局变量中，命令执行时由命令行传入的值覆盖。
