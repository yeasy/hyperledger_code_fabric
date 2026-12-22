#### filter.go

> Source version: Fabric 1.4 and earlier

This file defines the interface for message filter rules and a rule set.

```go
type Rule interface {
	// Apply applies the rule to the given Envelope, either successfully or returns error
	Apply(message *ab.Envelope) error
}
type RuleSet struct {
	rules []Rule
}
```

The NewRuleSet function creates a rule set from a list of rules.

#### Apply

The Apply method of RuleSet applies each rule in order. It stops and returns the error as soon as a rule fails, and returns nil if all rules pass.
