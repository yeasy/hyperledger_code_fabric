#### fsblkstorage Package

> Source version: Fabric 1.4 and earlier

The fsblkstorage package implements two public interfaces, BlockStoreProvider and BlockStore,
and one internal object, blockfileMgr.

##### fsBlockStore Implements the BlockStore Interface
fsBlockStore implements the BlockStore interface. It supports adding blocks, retrieving blockchain information,
and looking up blocks and transactions by various keys. It is a thin wrapper around blockfileMgr,
which contains all the implementation logic.

##### FsBlockstoreProvider Implements the BlockStoreProvider Interface
Each ledger has its own BlockStore. BlockStoreProvider manages these instances. (It is not thread-safe,
so callers can invoke OpenBlockStore only once per ledger. The implementation could be improved here.)

##### The Internal blockfileMgr Object

blockfileMgr is the core object in this package. It loads, reads, and writes blocks in the file system and performs index lookups.
Its methods coordinate these operations and rely on several other key internal interfaces and data structures: index, blockfileStream, and checkpointInfo.

```go
type blockfileMgr struct {
	rootDir           string  // Root directory for files (chains/{ledger_id})
	conf              *Conf   // Configuration, including the root directory for other ledgers' files and the maximum blockfile size
	db                *leveldbhelper.DBHandle // Stores checkpoints and indexes in the local LevelDB database.
	index             index // A configuration-derived map specifying which attributes this ledger must index
	cpInfo            *checkpointInfo // Checkpoint
	cpInfoCond        *sync.Cond
	currentFileWriter *blockfileWriter // Output stream that appends to the existing file.
	bcInfo            atomic.Value  // Atomic value storing the current ledger height (latest block number + 1), the latest block's header hash, and the previous block's hash
}
```

Initialization:

1. Load the current checkpoint and save it to db.
2. Create an output stream based on the checkpoint and save bcInfo.
3. If the chain is not empty, synchronize the indexes in db.

Core operations:

Adding a block

1. Check that the block number matches the current ledger height.
2. Check whether the sum of the block size in bytes, the number of bytes used to encode that size, and the current file offset exceeds the maximum file size.
3. If it does, call blockfileMgr.moveToNextFile(), which updates currentFileWriter and cpInfo.
4. Write the block.
5. Update and save the checkpoint.
6. Index the block information in db.
7. Update bcInfo.

Looking up a transaction

1. Use the index object to look up the transaction's location.
2. Open the corresponding file stream, skip offset bytes, and read bytesLength bytes.
3. Wrap the result in an envelope structure and return it.

###### Indexes
blockIndex provides indexing and lookup functions.

```go
type blockIndex struct {
	indexItemsMap map[blkstorage.IndexableAttr]bool // Attributes to index
	db            *leveldbhelper.DBHandle
}
```

Core operation: Indexing a block

1. The input is a blockIdxInfo object containing the block number, hash, location in the file, and a list of transaction locations within the block.
2. There are 6 indexes. For each one, check whether it appears in the indexItemsMap map. If it does, create an index entry.
3. Write a record to db using the appropriate index key. The first character of the database key differs for each index. The value is typically
   {blockfile number, offset within the file, content length}. It identifies the location of an object, usually a block or transaction, in the file system.
4. Supported indexes: block hash to block location, block number to block location, transaction ID to transaction location, (block number, transaction number) to transaction location, transaction ID to block location,
   and transaction ID to transaction validation code.



###### Building Checkpoint Information from Block Files

A checkpoint contains the following information:

```go
{
	latestFileChunkSuffixNum int // Highest file number
	latestFileChunksize      int // Offset of the last block in the file
	isChainEmpty             bool // Whether the entire system contains no blocks
	lastBlockNumber          uint64 // Number of the last block
}
```

1. If db has no blkMgrInfo entry:
    - Return the highest file number among the blockfile_ files in the file system.
    - Read the last block from the highest-numbered blockfile_ file.
    - Set lastBlockNumber to the number in that block's header.
2. If db has a blkMgrInfo entry:
    - Read the file identified by the recorded last file number and refresh the remaining checkpoint fields.

Checkpoint information is stored under the key "blkMgrInfo" in the database named after this ledgerId.

###### blockfileStream

blockfileStream reads a single blockfile according to its storage format, returning each block's byte array and location in the file.
The storage format for blocks in a blockfile is:

`[ {8 bytes (size of block0), byte array containing block0},..., {8 bytes (size of blocki), byte array containing blocki}]`

```go
type blockfileStream struct {
	fileNum       int       // Blockfile number
	file          *os.File  // File object
	reader        *bufio.Reader   // File input stream
	currentOffset int64           // Current read offset
}
```

The blockStream object extends blockfileStream to read blocks sequentially across multiple blockfiles.
