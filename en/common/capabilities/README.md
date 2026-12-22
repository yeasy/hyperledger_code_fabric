## capabilities Package

> Source version: Fabric 1.4 and earlier

This package defines channel, orderer, and application capabilities. Nodes use them to determine which features a channel has enabled.

Application features include:

* Private data (collections) lets some of the organizations in a channel share data among themselves. Support was experimental in 1.1 and became official in 1.2.
* Access control lists (ACLs) have been supported since 1.2.
* Key-level endorsement policies (FAB-8812) assign different endorsement policies to different keys. They have been supported since 1.3.
* Resource trees were an experimental feature in 1.1. Version 1.4 keeps only the capability name, with no implementation.
* New chaincode lifecycle management is not enabled in 1.4 and has been supported since 2.0.
