### getlevel.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer logging getlevel <logger>` command.

The handler, `getLevel()`, validates the arguments and initializes the command factory. It then calls `AdminClient.GetModuleLogLevel()` to query the peer for the level of the given logger and prints the result.
