### ccproviderimpl.go

> 源码版本：Fabric 1.4 及更早版本

CCProviderImpl 结构实现 ccprovider.ChaincodeProvider 接口，供其他包执行和停止链码。各方法都直接调用 ChaincodeSupport 的同名方法。

```go
type CCProviderImpl struct {
	cs *ChaincodeSupport
}
```

主要方法包括：

* `Execute()`：执行链码，返回应答和链码事件。
* `ExecuteLegacyInit()`：实例化或升级时执行链码的 `Init()` 方法。此时 lscc 中还没有提交该链码的数据，因此由调用者直接传入链码信息。
* `Stop()`：停止链码。
