#### store\_impl.go

> 源码版本：Fabric 1.4 及更早版本

`store` 结构实现 `Store` 接口，数据保存在 LevelDB 中。

#### Prepare

1. 检查没有等待提交的数据，并且区块号是下一个待提交的区块。
2. 将私有数据拆分为三类条目：dataEntries 是私有数据本身；expiryEntries 记录设置了 BTL（block to live）的数据何时过期；missingDataEntries 记录缺失的私有数据。
3. 将这些条目和 pendingCommitKey（表示等待提交）在一次批量操作中写入数据库。
4. 将 batchPending 设置为 true。

#### Commit

1. 在一次批量操作中删除 pendingCommitKey，并将 lastCommittedBlkkey 更新为新的区块号。
2. 将 batchPending 设置为 false，lastCommittedBlock 设置为新的区块号。
3. 每提交 `ledger.pvtdataStore.purgeInterval` 个区块（默认为 100），启动协程，根据 expiryEntries 删除已过期的私有数据和对应的条目。
