## Chaincode Installation Process

> Source version: Fabric 1.4 and earlier, update pending

Chaincode installation consists of two main parts:

* The client packages the installation message.
* The peer processes the request.

### Packaging the Installation Message on the Client

The client bundles the chaincode source code, environment information, and other resources into a Chaincode Install Package (CIP) and sends it to the specified peer. This process requires communication only with the peer.

The main steps are as follows:

* First, construct a signed proposal (SignedProposal).
	* Call `InitCmdFactory(isEndorserRequired, isOrdererRequired bool) (*ChaincodeCmdFactory, error)` to initialize helper structures such as EndoserClient for communicating with the peer, BroadcastClient for communicating with the orderer, and Signer for signing. All chaincode subcommands perform this step, initializing the structures they need.
	* Parse the command-line arguments to determine whether to read the ChaincodeDeploymentSpec (CDS) directly from the supplied package or construct it from local chaincode source files using the supplied arguments.
	* To construct the CDS locally, first create a ChaincodeSpec (CS) using the path, name, and other information supplied on the command line.
	* Combine the ChaincodeSpec with the chaincode package data to create a ChaincodeDeploymentSpec with an empty chainID. Call the local `install(msg proto.Message, cf *ChaincodeCmdFactory) error` method.
	* The install method uses the supplied ChaincodeDeploymentSpec to construct a ChaincodeSpec for invoking the Lifecycle System Chaincode (LSCC). Type is ChaincodeSpec_GOLANG, ChaincodeId.Name is “lscc”, and Input is “install” + ChaincodeDeploymentSpec. The method then wraps the ChaincodeSpec in a ChaincodeInvocationSpec (CIS) for LSCC.
	* Add headers to the LSCC ChaincodeInvocationSpec to create a Proposal. In the channel header, the type is ENDORSER_TRANSACTION, and TxID is the hash of a nonce concatenated with the signer's identity.
	* Sign the Proposal to produce a SignedProposal message.
* Use EndorserClient to send the signed proposal over a gRPC channel to the peer's `ProcessProposal(ctx context.Context, in *SignedProposal, opts ...grpc.CallOption) (*ProposalResponse, error)` interface.
* The peer simulates the transaction that invokes the lifecycle chaincode and checks the format, signature, permissions, and other requirements. If the checks pass, the peer saves the package to the local file system.

The following figure shows SignedProposal, the key data structure in chaincode installation. Most chaincode commands use a similar structure. The main differences lie in the parameters of ChannelHeader and ChaincodeSpec.

![Data structures used during chaincode installation](_images/chaincode_install_structure.png)

*Source: [Blockchain Guide](https://github.com/yeasy/blockchain_guide/blob/master/10_fabric_op/_images/chaincode_install_structure.png), by yeasy. [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).*
