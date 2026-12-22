### chaincode.go

> Source version: Fabric 1.4 and earlier

Initializes and registers the chaincode subcommands.

#### Cmd(cf \*ChaincodeCmdFactory) \*cobra.Command

Registers the chaincode subcommands install, instantiate, invoke, list, package, query, signpackage, and upgrade. peer/main.go calls this function when it registers the chaincode command.

#### init()

Calls `resetFlags()` to define the flags of the subcommands and their default values. For example, `-l` defaults to golang and `-c` to {}. The values are kept in global variables in this file, and values given on the command line override the defaults.
