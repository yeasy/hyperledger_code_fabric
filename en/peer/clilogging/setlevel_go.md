### setlevel.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer logging setlevel <logger> <log level>` command.

The handler, `setLevel()`, calls `AdminClient.SetModuleLogLevel()`, and the peer appends `<logger>=<log level>` to the current logging spec. `<logger>` is a logger name. It also covers the loggers below it, so `gossip` covers `gossip.comm`.
