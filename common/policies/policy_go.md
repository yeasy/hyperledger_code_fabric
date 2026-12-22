### policy.go

> 源码版本：Fabric 1.4 及更早版本

定义策略相关的接口和策略管理器 ManagerImpl。主要接口包括：

* Policy：判断一组签名是否满足策略。
* Provider：根据序列化的策略创建 Policy。
* Manager：按名称查找策略，按路径查找子管理器。
* ChannelPolicyManagerGetter：获取指定通道的策略管理器。

ManagerImpl 结构实现了 Manager 接口，与通道配置中的组一一对应。查找的策略不存在时，GetPolicy 返回一个总是拒绝的策略和 false。

```go
type ManagerImpl struct {
	path     string // The group level path
	policies map[string]Policy
	managers map[string]*ManagerImpl
}
```
