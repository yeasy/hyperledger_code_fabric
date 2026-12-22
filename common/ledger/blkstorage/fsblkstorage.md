#### fsblkstorage 包

> 源码版本：Fabric 1.4 及更早版本

fsblkstorage 包基于文件系统实现了 BlockStoreProvider 和 BlockStore 两个接口，核心是内部对象 blockfileMgr。

##### fsBlockStore 实现 BlockStore 接口

fsBlockStore 支持添加区块、查询区块链信息，以及按多种关键字查询区块和交易。它是对 blockfileMgr 的简单封装，具体逻辑均在 blockfileMgr 中。

##### FsBlockstoreProvider 实现 BlockStoreProvider 接口

BlockStore 与账本一一对应，由 FsBlockstoreProvider 统一管理。FsBlockstoreProvider 不是线程安全的，对同一个账本只应调用一次 OpenBlockStore。

##### blockfileMgr 内部对象

blockfileMgr 负责区块文件的读写和索引查询，依赖 index、blockfileStream 和 checkpointInfo 等内部接口和数据结构。

```go
type blockfileMgr struct {
	rootDir           string                  // 本账本的区块文件目录（chains/{ledger_id}）
	conf              *Conf                   // 区块存储的顶层目录和单个区块文件的大小上限
	db                *leveldbhelper.DBHandle // 本地 LevelDB 的句柄，存储检查点和索引
	index             index                   // 索引接口，由 blockIndex 实现
	cpInfo            *checkpointInfo         // 检查点
	cpInfoCond        *sync.Cond              // 检查点更新时，唤醒等待新区块的迭代器
	currentFileWriter *blockfileWriter        // 向当前区块文件追加数据
	bcInfo            atomic.Value            // 账本高度（最新区块编号 + 1）、最新区块和前一区块的哈希
}
```

初始化过程：

1. 从 db 加载检查点并与区块文件同步；若 db 中没有检查点，则扫描区块文件生成。随后将检查点保存到 db。
2. 打开最后一个区块文件，截断末尾不完整的区块。
3. 创建索引对象。如果链非空，为尚未索引的区块补建索引。
4. 根据最后一个区块设置 bcInfo。

增加区块：

1. 检查区块编号是否等于当前高度，区块头中的 PreviousHash 是否等于最新区块的哈希。
2. 如果写入后当前文件会超过大小上限，则调用 moveToNextFile() 切换到新文件，并更新 currentFileWriter 和 cpInfo。
3. 写入区块的长度和内容。
4. 将新的检查点保存到 db。
5. 在 db 中索引区块信息。
6. 更新内存中的 cpInfo 和 bcInfo。

第 3、4 步失败时，会将文件截断到写入前的大小。

查询交易：

1. 通过 index 查到交易的位置。
2. 打开对应文件，从 offset 处读取 bytesLength 字节。
3. 解析为 Envelope 结构并返回。

###### 索引

blockIndex 实现索引的写入和查询。

```go
type blockIndex struct {
	indexItemsMap map[blkstorage.IndexableAttr]bool // 需要索引的属性
	db            *leveldbhelper.DBHandle
}
```

索引区块时，传入的 blockIdxInfo 包含区块的编号、哈希、元数据、在文件中的位置，以及各交易在区块中的位置。对于下列 6 种索引，只写入 indexItemsMap 中启用的种类，不同种类的键以不同的首字符区分。

| 键 | 值 |
| --- | --- |
| 区块哈希 | 区块位置 |
| 区块编号 | 区块位置 |
| 交易 ID | 交易位置 |
| 区块编号 + 交易序号 | 交易位置 |
| 交易 ID | 所在区块的位置 |
| 交易 ID | 交易校验码 |

位置由区块文件编号和在文件中的偏移组成，交易的位置还包括内容长度。交易 ID 重复时，以交易 ID 为键的索引只保留首次写入的记录。

###### 检查点

检查点的结构如下：

```go
type checkpointInfo struct {
	latestFileChunkSuffixNum int    // 最后一个区块文件的编号
	latestFileChunksize      int    // 该文件中完整区块的总字节数
	isChainEmpty             bool   // 该账本是否没有区块
	lastBlockNumber          uint64 // 最后一个区块的编号
}
```

检查点以“blkMgrInfo”为键，保存在账本对应的 db 句柄中。初始化时分两种情况：

* db 中没有检查点：扫描编号最大的区块文件，根据其中最后一个完整区块生成检查点；如果该文件中没有完整区块，再从前一个文件中查找最后一个区块。
* db 中已有检查点：如果最后一个区块文件的大小与检查点不一致，则从检查点记录的位置继续扫描，并更新检查点。

###### blockfileStream

blockfileStream 从单个区块文件中依次读取区块的内容和位置。区块在文件中的存储格式如下，长度采用 varint 编码：

```text
[{block0 的长度, block0 的内容}, ..., {blockN 的长度, blockN 的内容}]
```

```go
type blockfileStream struct {
	fileNum       int           // 区块文件的编号
	file          *os.File
	reader        *bufio.Reader
	currentOffset int64         // 当前读取位置
}
```

blockStream 基于 blockfileStream 实现，支持依次读取多个区块文件。
