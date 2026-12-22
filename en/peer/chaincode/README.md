## chaincode

> Source version: Fabric 1.4 and earlier

Handles the `peer chaincode` subcommands.

* install, instantiate, upgrade, invoke, query, and list work in a similar way. They create a proposal, sign it, send it to a peer, and process the ProposalResponse that comes back.
* instantiate, upgrade, and invoke also use the response to create a signed transaction (SignedTX) and send it to the orderer.
* package and signpackage run locally.

The following table shows the main arguments of each subcommand. Of these options, list uses only `-C`, which is required with `--instantiated`. signpackage uses none of them; its arguments are the input and output package files.

| Command | -C Channel | -c Chaincode arguments | -E escc | -n Name | -o orderer | -p Path | -P Endorsement policy | -v Version | -V vscc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| install | Unsupported | Optional | Unsupported | Required | Ignored | Required | Unsupported | Required | Unsupported |
| instantiate | Required | Required | Optional | Required | Optional | Unsupported | Optional | Required | Optional |
| upgrade | Required | Required | Optional | Required | Optional | Ignored | Optional | Required | Optional |
| package | Unsupported | Optional | Unsupported | Required | Ignored | Required | Unsupported | Required | Unsupported |
| invoke | Required | Required | Unsupported | Required | Optional | Unsupported | Unsupported | Unsupported | Unsupported |
| query | Required | Required | Unsupported | Required | Ignored | Unsupported | Unsupported | Unsupported | Unsupported |

* Unsupported: the command reports an error if the argument is given.
* Ignored: the command accepts the argument, but it has no effect.
* Optional: if the argument is omitted, the command uses a default value or finds the value itself. Without `-o`, it takes the orderer address from the channel configuration.
* Required: the argument must be given. install does not need `-n`, `-p`, or `-v` when it installs an existing package file.
