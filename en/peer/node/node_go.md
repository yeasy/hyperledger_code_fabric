### node.go

> Source version: Fabric 1.4 and earlier

The node command supports subcommands such as start and status.

```golang
// Cmd returns the cobra command for Node
func Cmd() *cobra.Command {
    nodeCmd.AddCommand(startCmd())
    nodeCmd.AddCommand(statusCmd())

    return nodeCmd
}
```
