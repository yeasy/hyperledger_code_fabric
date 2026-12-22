### revertlevels.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer logging revertlevels` command.

The handler, `revertLevels()`, calls `AdminClient.RevertLogLevels()` to ask the peer to restore the logging spec it had at startup.
