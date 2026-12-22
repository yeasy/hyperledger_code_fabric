### inproccontroller

> 源码版本：Fabric 1.4 及更早版本

在 Peer 进程内以协程运行系统链码，通过内存中的 Go channel 与 ChaincodeSupport 交换消息，不使用 gRPC 和 Docker。
