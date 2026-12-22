### logging.go

> Source version: Fabric 1.4 and earlier

The entry point for `peer `logging commands.

Supports subcommands such as getlevel\|setlevel\|revertlevels.

```go
// Cmd returns the cobra command for Logging
func Cmd(cf *LoggingCmdFactory) *cobra.Command {
	loggingCmd.AddCommand(getLevelCmd(cf))
	loggingCmd.AddCommand(setLevelCmd(cf))
	loggingCmd.AddCommand(revertLevelsCmd(cf))

	return loggingCmd
}
```
