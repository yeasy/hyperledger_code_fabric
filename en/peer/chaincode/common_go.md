### common.go

> Source version: Fabric 1.4 and earlier

Provides common utility functions.

#### checkspec

Validates the chaincode specification for the target programming language.

#### getChaincodeDeploymentSpec

Retrieves the chaincode deployment specification.

* checkSpec validates the chaincode specification.

* GetChaincodePackageBytes retrieves the chaincode source for the target language in the Docker container. For example, for Go, it compresses the source into a .tar.gz file. See core/platforms for details.

* Constructs and returns a pb.ChaincodeDeploymentSpec structure.

#### getChaincodeSpec

* checkChaincodeCmdParams validates the command arguments.

* Retrieves the chaincode specification from the CLI command. The command arguments have already been parsed and stored in the global variables defined in chaincode.go. This function assembles those variables into a pb.ChaincodeSpec structure.

#### chaincodeInvokeOrQuery\(cmd \*cobra.Command, args \[\]string, invoke bool, cf \*ChaincodeCmdFactory\)

* Retrieves the chaincode details, including information from the command, such as the channel (-C), name (-n), and arguments (-c).
* Calls ChaincodeInvokeOrQuery\(\), which creates and signs a proposal and sends it to an endorser for execution. Once it receives the proposalResponse, it assembles a complete signed transaction of type Envelope, sends the envelope to the orderer for ordering, and returns the proposalResponse.
* For an invocation, checks the proposalResponse and calls GetChaincodeAction for further processing.
* Returns nil.

#### getCollectionConfigFromFile

#### getCollectionConfigFromBytes

Reads the collection configuration from a file.

#### InitCmdFactory

Initializes the chaincode command factory.

* If the command needs to communicate with an endorser, creates an endorserClient. See NewPeerClientFromEnv in peerclient.go.
* Retrieves the default signing identity.
* If the command needs to communicate with an orderer, creates a BroadcastClient. If the configuration specifies no orderer address, the function calls GetOrdererEndpointOfChainFnc to retrieve all orderer addresses, selects the first one, and calls GetBroadcastClientFnc to obtain a BroadcastClient. If the configuration specifies an orderer address, it calls GetBroadcastClientFnc directly.
* Assembles the information obtained above into a ChaincodeCmdFactory and returns it.

#### ChaincodeInvokeOrQuery\(spec \*pb.ChaincodeSpec...\)

This function performs the actual chaincode invocation. The lowercase chaincodeInvokeOrQuery function described above parses the command.

* Creates a chaincode invocation specification and a proposal.
* Signs the proposal.
* Calls endorserClient.ProcessProposal over gRPC to have the endorser execute the proposal.
* Receives the proposalResponse. For a query, returns the result immediately. For a transaction invocation, calls CreateSignedTx to sign the transaction, uses BroadcastClient to send it to the orderer for ordering, and returns the response.
