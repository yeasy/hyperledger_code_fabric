### setlevel.go

The entry point for the `peer logging setlevel` command. For example, peer `logging` setlevel  &lt;module regular expression&gt; &lt;log level&gt;

The command handler, setLevel, first calls InitCmdFactory for initialization and then calls the peer over gRPC.

* Calls AdminClient.SetModuleLogLevel over gRPC to set the module's log level on the peer.
