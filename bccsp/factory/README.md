## factory

> 源码版本：Fabric 1.4 及更早版本

提供工厂模式支持，包括若干类型的 BCCSP 工厂实现。

通用工厂接口为：

```go
type BCCSPFactory interface {

	// Name returns the name of this factory
	Name() string

	// Get returns an instance of BCCSP using opts.
	Get(opts *FactoryOpts) (bccsp.BCCSP, error)
}
```

实现了三个工厂结构：

* SWFactory：创建软件实现的 BCCSP；
* PKCS11Factory：创建基于硬件安全模块的 BCCSP，仅在编译时指定 `pkcs11` 构建标签后可用；
* PluginFactory：以 Go 插件形式加载 BCCSP 实现。
