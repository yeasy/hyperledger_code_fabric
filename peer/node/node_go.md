### node.go

> 源码版本：Fabric 1.4 及更早版本

node 子命令进一步支持 start、status 等子命令。

```golang
// Cmd returns the cobra command for Node
func Cmd() *cobra.Command {
    nodeCmd.AddCommand(startCmd())
    nodeCmd.AddCommand(statusCmd())

    return nodeCmd
}
```



