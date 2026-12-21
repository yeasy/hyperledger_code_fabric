## Chaincode Queries

> Source version: Fabric 1.4 and earlier, update pending

The main steps are as follows.

* Use the supplied parameters to construct a signed proposal and send it to the specified peer through endorserClient.
* If the request succeeds, obtain the ProposalResponse and print the contents of proposalResp.Response.Payload.

Note the difference between invoke and query. A query returns the query result and does not require creating a SignedTx or sending it to the orderer.
