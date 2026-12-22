### getlevel.go

> Source version: Fabric 1.4 and earlier

The entry point for the `peer logging getlevel` command. For example, peer `logging getlevel` &lt;module&gt;

The command handler, getLevel, first calls InitCmdFactory for initialization and then queries the peer.

* Calls AdminClient.GetModuleLogLevel over gRPC to query the peer for the module's log level.

It sends the resulting logResponse to the logger.
