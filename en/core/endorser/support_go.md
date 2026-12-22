### support.go

> Source version: Fabric 1.4 and earlier

The SupportImpl structure implements the endorser.Support interface. It wraps the functions of other components that Endorser needs.

#### IsSysCCAndNotInvokableExternal

Checks whether the chaincode is a system chaincode that cannot be called from outside.

#### GetTxSimulator

Returns a transaction simulator for the ledger of the given channel. Each transaction uses its own simulator, identified by txid.

#### GetHistoryQueryExecutor

Returns the HistoryQueryExecutor for the ledger of the given channel.

#### GetTransactionByID

Gets transaction information by txid.

#### GetLedgerHeight

Returns the block height of the ledger of the given channel.

#### IsSysCC

Checks whether the chaincode is a system chaincode.

#### GetChaincodeDeploymentSpecFS

Reads the ChaincodeDeploymentSpec of an installed chaincode from the local file system.

#### Execute

Runs the configured decorators on the chaincode input and then calls `ChaincodeSupport.Execute()` to execute the chaincode.

#### ExecuteLegacyInit

Starts the chaincode and runs its `Init()` method during instantiation or upgrade.

#### GetChaincodeDefinition

Returns the ccprovider.ChaincodeDefinition structure of the chaincode.

#### CheckACL

Checks whether the signed proposal satisfies the channel's ACL policy.

#### IsJavaCC

Checks whether the chaincode is written in Java.

#### CheckInstantiationPolicy

Checks whether the instantiation policy in the chaincode definition matches the one in the locally installed package.

#### GetApplicationConfig

Gets the Application configuration of the channel.
