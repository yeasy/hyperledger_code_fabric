### shim

> Source version: Fabric 1.4 and earlier

The shim package lets chaincode interact with the ledger.

The ChaincodeStub struct plays a central role. It provides methods that user-written chaincode can call to interact with the ledger. For example, PutState and GetState write and query the state of key-value pairs on the ledger.


User chaincode --> ChaincodeStub --> Handler -----ChaincodeMessage -----> Peer
