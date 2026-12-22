### common.go

> Source version: Fabric 1.4 and earlier

Provides functions shared by the subcommands.

#### checkSpec

Calls `platformRegistry.ValidateSpec()` to check, for the given chaincode language, whether the path in a ChaincodeSpec is valid.

#### getChaincodeDeploymentSpec

Builds and returns a ChaincodeDeploymentSpec structure. install and package need the code to be packaged, so they set the crtPkg parameter to true. In that case, unless development mode is on, the function does the following.

* It calls `checkSpec()` to check the chaincode specification.
* It calls `container.GetChaincodePackageBytes()`, which reads the local source code, packages it as .tar.gz data in a way that depends on the language, and puts the result in the CodePackage field. See [platforms](../../core/chaincode/platforms/README.md).

instantiate and upgrade do not package the code, so CodePackage is empty.

#### getChaincodeSpec

* Calls `checkChaincodeCmdParams()` to check the command arguments.
* Builds a pb.ChaincodeSpec structure from the arguments, which have already been parsed into the global variables defined in chaincode.go.

#### chaincodeInvokeOrQuery(cmd \*cobra.Command, invoke bool, cf \*ChaincodeCmdFactory)

The entry function for the invoke and query commands.

* It calls `getChaincodeSpec()` to get the chaincode specification, including the chaincode name and the call arguments.
* It calls `ChaincodeInvokeOrQuery()` to make the call and gets a ProposalResponse.
* It returns an error if the response has no endorsement.
* For invoke, it decodes the ChaincodeAction in the response and logs the result returned by the chaincode. For query, it prints Response.Payload, as a string by default, as raw bytes with `-r`, or in hexadecimal with `-x`. The two options cannot be used together.

#### getCollectionConfigFromFile and getCollectionConfigFromBytes

Read a private data collection configuration in JSON format and convert it to a serialized CollectionConfigPackage structure.

#### InitCmdFactory

Creates the clients that a subcommand needs and returns them in a ChaincodeCmdFactory.

* If the command needs a peer, it creates an EndorserClient and a DeliverClient for each peer address. Only invoke supports more than one peer.
* It gets the client TLS certificate and the default signing identity.
* If the command needs the orderer, it creates a BroadcastClient. If no orderer address is given, it first asks the peer for the orderer addresses in the channel configuration and uses the first one.

#### ChaincodeInvokeOrQuery(spec \*pb.ChaincodeSpec...)

Makes the actual chaincode call.

* It builds a ChaincodeInvocationSpec, then creates and signs a proposal.
* It calls `ProcessProposal()` on each EndorserClient in turn, so that each peer executes and endorses the proposal.
* For a query, it returns the first response.
* For an invocation, if the status code of the first response is 400 or higher, it returns without sending a transaction. Otherwise, it calls `CreateSignedTx()` to assemble a signed transaction from all responses and sends it to the orderer through the BroadcastClient. The contents of all responses must match.
* With `--waitForEvent`, it waits until all the given peers have committed the transaction, for up to 30 seconds by default.
