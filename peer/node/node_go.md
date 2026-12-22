### node.go

> 源码版本：Fabric 1.4 及更早版本

注册 node 的 4 个子命令。

```go
// Cmd returns the cobra command for Node
func Cmd() *cobra.Command {
	nodeCmd.AddCommand(startCmd())
	nodeCmd.AddCommand(statusCmd())
	nodeCmd.AddCommand(resetCmd())
	nodeCmd.AddCommand(rollbackCmd())
	return nodeCmd
}
```
