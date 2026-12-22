### support.go

> Source version: Fabric 1.4 and earlier

This file implements the endorser.Support interface and provides common endorser operations.

#### IsSysCCAndNotInvokableExternal

Returns whether the chaincode is system chaincode that cannot be invoked externally.

#### GetTxSimulator

Returns a transaction simulator for the peer's ledger. A client can have multiple transaction simulators, distinguished by txid.

#### GetHistoryQueryExecutor

Returns the HistoryQueryExecutor for the peer's ledger.

#### GetTransactionByID

Retrieves transaction information by txid.

#### IsSysCC

Returns whether the chaincode is system chaincode.

#### Execute

Executes a proposal.

* For chaincode deployment, call Execute.
* For chaincode invocation, first decorate the chaincode input, then call ExecuteChaincode.

#### GetChaincodeDefinition

Returns the resourcesconfig.ChaincodeDefinition struct for the chaincode.

#### CheckACL

Checks whether the signed proposal satisfies the ACL policy.

#### IsJavaCC

Returns whether the chaincode is written in Java.

#### CheckInstantiationPolicy

Checks whether the instantiation policy on the ledger matches the one in the chaincode's ChaincodeDefinition.

#### GetApplicationConfig

Retrieves the channel's SharedConfig settings.

#### shorttxid

Truncates txid to at most 8 characters.
