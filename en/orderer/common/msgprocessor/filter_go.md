#### filter.go

> Source version: Fabric 1.4 and earlier

This file implements message filters.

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

The Apply method of RuleSet applies each Rule in order and returns a result indicating whether the message is valid.
