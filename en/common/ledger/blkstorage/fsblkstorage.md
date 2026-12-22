#### fsblkstorage Package

> Source version: Fabric 1.4 and earlier

The fsblkstorage package implements the BlockStoreProvider and BlockStore interfaces on top of the file system. Its core is an internal object, blockfileMgr.

##### fsBlockStore Implements the BlockStore Interface

fsBlockStore supports adding blocks, retrieving blockchain information, and looking up blocks and transactions by various keys. It is a thin wrapper around blockfileMgr, which contains all the implementation logic.

##### FsBlockstoreProvider Implements the BlockStoreProvider Interface

Each ledger has its own BlockStore, and FsBlockstoreProvider manages these instances. FsBlockstoreProvider is not thread-safe, and OpenBlockStore should be called only once per ledger.

##### The Internal blockfileMgr Object

blockfileMgr reads and writes block files and performs index lookups. It relies on internal interfaces and data structures such as index, blockfileStream, and checkpointInfo.

```go
type blockfileMgr struct {
	rootDir           string                  // Directory for this ledger's block files (chains/{ledger_id})
	conf              *Conf                   // Top-level block storage directory and maximum block file size
	db                *leveldbhelper.DBHandle // Handle to the local LevelDB, which stores the checkpoint and indexes
	index             index                   // Index interface, implemented by blockIndex
	cpInfo            *checkpointInfo         // Checkpoint
	cpInfoCond        *sync.Cond              // Wakes iterators waiting for new blocks when the checkpoint changes
	currentFileWriter *blockfileWriter        // Appends data to the current block file
	bcInfo            atomic.Value            // Ledger height (latest block number + 1) and the hashes of the latest and previous blocks
}
```

Initialization:

1. Load the checkpoint from db and synchronize it with the block files. If db has no checkpoint, build one by scanning the block files. Then save the checkpoint to db.
2. Open the last block file and truncate any incomplete block at its end.
3. Create the index object. If the chain is not empty, index any blocks that have not been indexed yet.
4. Set bcInfo based on the last block.

Adding a block:

1. Check that the block number equals the current height and that PreviousHash in the block header equals the hash of the latest block.
2. If the write would push the current file over the size limit, call moveToNextFile() to switch to a new file, which updates currentFileWriter and cpInfo.
3. Write the block's length and contents.
4. Save the new checkpoint to db.
5. Index the block information in db.
6. Update cpInfo and bcInfo in memory.

If step 3 or 4 fails, the file is truncated to its size before the write.

Looking up a transaction:

1. Use index to find the transaction's location.
2. Open the corresponding file and read bytesLength bytes starting at offset.
3. Parse the result into an Envelope structure and return it.

###### Indexes

blockIndex writes and queries the indexes.

```go
type blockIndex struct {
	indexItemsMap map[blkstorage.IndexableAttr]bool // Attributes to index
	db            *leveldbhelper.DBHandle
}
```

To index a block, the caller passes a blockIdxInfo object containing the block's number, hash, metadata, and location in the file, along with the location of each transaction within the block. There are 6 types of index. Only the types enabled in indexItemsMap are written, and the first character of the key identifies the type.

| Key | Value |
| --- | --- |
| Block hash | Block location |
| Block number | Block location |
| Transaction ID | Transaction location |
| Block number + transaction number | Transaction location |
| Transaction ID | Location of the containing block |
| Transaction ID | Transaction validation code |

A location consists of the block file number and the offset within the file. The location of a transaction also includes the content length. If a transaction ID is repeated, the indexes keyed by transaction ID keep only the first record.

###### Checkpoint

A checkpoint has the following structure:

```go
type checkpointInfo struct {
	latestFileChunkSuffixNum int    // Number of the last block file
	latestFileChunksize      int    // Total size in bytes of the complete blocks in that file
	isChainEmpty             bool   // Whether this ledger has no blocks
	lastBlockNumber          uint64 // Number of the last block
}
```

The checkpoint is stored under the key "blkMgrInfo" through the ledger's db handle. Initialization handles two cases:

* If db has no checkpoint, the highest-numbered block file is scanned and a checkpoint is built from its last complete block. If that file contains no complete block, the last block is located in the preceding file.
* If db has a checkpoint, the size of the last block file is compared with it. If they differ, scanning resumes from the recorded position and the checkpoint is updated.

###### blockfileStream

blockfileStream reads the contents and locations of blocks sequentially from a single block file. Blocks are stored in the following format, with lengths encoded as varints:

```text
[{length of block0, contents of block0}, ..., {length of blockN, contents of blockN}]
```

```go
type blockfileStream struct {
	fileNum       int           // Block file number
	file          *os.File
	reader        *bufio.Reader
	currentOffset int64         // Current read position
}
```

blockStream builds on blockfileStream to read blocks sequentially across multiple block files.
