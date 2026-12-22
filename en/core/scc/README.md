## scc

> Source version: Fabric 1.4 and earlier

Registers and deploys system chaincode (SCC). System chaincode runs inside the peer process and does not use containers.

The main ones in 1.4.12 are:

* lscc manages the installation, instantiation, upgrade, and query of user chaincode.
* cscc manages the channels that the peer joins and queries channel configuration.
* qscc queries blocks and transactions in the ledger.

System chaincode must be enabled under `chaincode.system` in core.yaml. When the peer starts, it deploys them once outside any channel and then once on each channel that it joins.

escc and vscc are now the names of an endorsement plugin and a validation plugin. They are no longer system chaincodes, but the names are still reserved and cannot be used for user chaincode.
