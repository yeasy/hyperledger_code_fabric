## chaincode

> Source version: Fabric 1.4 and earlier

The install, instantiate, invoke, query, and related commands follow a similar sequence. They create a Proposal, send it to a peer, and receive a Response.

Subcommands such as instantiate, upgrade, and invoke also use the Response to create a SignedTX and send it to the orderer.

The package and signpackage subcommands run locally.

The following table shows which global options each subcommand supports.

| Command | -C Channel | -c Chaincode arguments | -E escc | -n Name | -o Orderer | -p Path | -P policy | -v Version | -V vscc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| install | Unsupported | Supported | Unsupported | Required | Unsupported | Required | Unsupported | Required | Unsupported |
| instantiate | Required | Required | Supported | Required | Supported | Unsupported | Supported | Required | Supported |
| upgrade | Required | Required | Supported | Required | Supported | Unsupported | Unsupported | Required | Supported |
| package | Unsupported | Supported | Unsupported | Required | Unsupported | Required | Unsupported | Required | Unsupported |
| invoke | Supported | Required | Unsupported | Required | Supported | Unsupported | Unsupported | Unsupported | Unsupported |
| query | Supported | Required | Unsupported | Required | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported |

* Unsupported means the command ignores the option even if specified.
* Supported means the command accepts the option. If omitted, the command may use a default value or determine the value automatically.
* Required means the option must be specified.
