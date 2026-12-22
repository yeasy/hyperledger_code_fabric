### committer\_impl.go

> 源码版本：Fabric 1.4 及更早版本

LedgerCommitter 结构体实现了 Committer 接口。

```go
type LedgerCommitter struct {
	PeerLedgerSupport
	eventer ConfigBlockEventer
}
```

各方法基本都通过调用内嵌的 PeerLedgerSupport（即账本）来实现。

#### NewLedgerCommitter 和 NewLedgerCommitterReactive

创建 LedgerCommitter 实例。后者可以指定回调函数 eventer，在收到配置区块时调用。Peer 为每个通道创建资源时使用后者，见 core/peer/peer.go。

#### CommitWithPvtData

提交区块和私有数据，处理流程如下：

* 调用 `preCommit()`。如果是配置区块，调用 eventer，更新 Peer 保存的当前配置区块；
* 调用账本的 `CommitWithPvtData()` 方法提交。

该方法不验证交易。交易在提交前由 [txvalidator](txvalidator/README.md) 验证。
