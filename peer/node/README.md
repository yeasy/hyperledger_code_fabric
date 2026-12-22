## node

> 源码版本：Fabric 1.4 及更早版本

负责 `peer node` 子命令。

* start：启动节点。
* status：查看节点状态。
* reset：把所有通道的账本重置到创世区块，执行前需先停止节点。
* rollback：把指定通道的账本回退到指定区块，执行前需先停止节点。

## 启动服务

`serve()` 依次初始化各组件并启动 gRPC 服务，步骤和顺序见 [start.go](start_go.md)。

## 查看状态

`status()` 向 Peer 的 admin 服务发送签名请求，并输出返回的状态，见 [status.go](status_go.md)。

## 停止服务

1.4.12 中已没有 stop 子命令，向 Peer 进程发送 SIGINT 或 SIGTERM 信号即可停止节点。
