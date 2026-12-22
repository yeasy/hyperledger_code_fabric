### chaincode.go

> Source version: Fabric 1.4 and earlier

Initializes and registers chaincode subcommands.

#### Cmd\(cf \_ChaincodeCmdFactory\) \_cobra.Command

Registers the chaincode subcommands install\|instantiate\|invoke\|package\|query\|signpackage\|upgrade\|list.
This function runs when the parent command, peer, registers its subcommands. See mainCmd.AddCommand\(\) in peer/main.go.

#### init\(\)

Initializes flag variables for the chaincode subcommands and assigns default values to many of them. When a command runs, the argument values supplied on the command line replace the corresponding variable values. All these variables are global variables defined in this file.
