### node.go

> Source version: Fabric 1.4 and earlier

Registers the four node subcommands.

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
