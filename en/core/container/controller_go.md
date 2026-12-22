### controller.go

> Source version: Fabric 1.4 and earlier

Defines VM, the abstract interface for a runtime environment. It has four methods: Start, Stop, Wait, and HealthCheck. There are currently two implementations, dockercontroller for user chaincode and inproccontroller for system chaincode.

VMController creates a VM of the requested type and runs start, stop, and other requests through its `Process()` method. Requests for the same chaincode take a lock and run one at a time.
