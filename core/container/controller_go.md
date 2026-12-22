### controller.go

> 源码版本：Fabric 1.4 及更早版本

定义运行环境的抽象接口 VM，包括 Start、Stop、Wait 和 HealthCheck 四个方法。目前有两种实现：dockercontroller（用户链码）和 inproccontroller（系统链码）。

VMController 根据类型创建 VM，并通过 `Process()` 方法执行启动、停止等请求。同一链码的请求会加锁，依次执行。
