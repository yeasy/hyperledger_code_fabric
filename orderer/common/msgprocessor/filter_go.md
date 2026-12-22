#### filter.go

> 源码版本：Fabric 1.4 及更早版本

定义消息过滤规则的接口和规则集合。

```go
type Rule interface {
	// Apply applies the rule to the given Envelope, either successfully or returns error
	Apply(message *ab.Envelope) error
}
type RuleSet struct {
	rules []Rule
}
```

NewRuleSet 函数用给定的规则列表创建规则集合。

#### Apply

RuleSet 的 Apply 方法按顺序执行各条规则。任一规则返回错误时，立即返回该错误；全部通过时返回 nil。
