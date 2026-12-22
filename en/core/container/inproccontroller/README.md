### inproccontroller

> Source version: Fabric 1.4 and earlier

Runs system chaincode as goroutines inside the peer process. It exchanges messages with ChaincodeSupport through in-memory Go channels, without gRPC or Docker.
