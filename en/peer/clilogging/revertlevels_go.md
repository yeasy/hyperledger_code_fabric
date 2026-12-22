### revertlevels.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer logging` revertlevels command.

The command handler, revertLevels, first calls InitCmdFactory for initialization and then calls the peer over gRPC.

* Calls AdminClient.RevertLogLevels over gRPC to ask the peer to restore the log levels in effect before its most recent startup.
