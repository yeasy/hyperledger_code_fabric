#### The callChaincode Method

> Source version: Fabric 1.4 and earlier, update pending

The main steps are as follows:

* If the transaction simulator is non-nil, add it to the key-value store in Context.
* Determine whether the chaincode being called is system chaincode. Create a CCContext containing the channel name, chaincode name, version number, transaction ID, SCC flag, signed Prop, and Prop.
* Call ExecuteChaincode() in core/chaincode/chaincodeexec.go to obtain the response (`response`) and the event (`ccevent`).
* Return `response` and `ccevent`.
