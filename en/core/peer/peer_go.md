### peer.go

> Source version: Fabric 1.4 and earlier

#### Peer Components

A key data structure is `chainSupport`.

```go
type chainSupport struct {
    bundleSource *resourcesconfig.BundleSource
    channelconfig.Resources
    channelconfig.Application
    ledger     ledger.PeerLedger
    fileLedger *fileledger.FileLedger
}
```

Its core methods include:

* Apply attempts to apply a `configtx` configuration to the new configuration.
* Ledger returns the peer ledger.
* GetMSPIDs returns the channel's MSP IDs.
* Sequence returns the sequence number.
* Reader returns a reader for the blockchain.
* Errored returns a channel that closes when the background receiver encounters an error.

#### Chain Components

Two basic data structures:

```go
// chain is a local struct to manage objects in a chain
type chain struct {
    cs        *chainSupport
    cb        *common.Block
    committer committer.Committer
}

// chains is a local map of chainID->chainObject
var chains = struct {
    sync.RWMutex
    list map[string]*chain
}{list: make(map[string]*chain)}
```

#### Initialize

This is one of the core peer initialization methods. The `peer node start` command calls it once the ledger and gossip services are ready. It restores and sets up all blockchains from persistent storage.

* Creates a weighted semaphore that limits the combined weight of concurrent operations.
* Assigns the blockchain initialization function.
* Initializes the blockchain ledger manager and retrieves all ledger IDs. For each ledger, it opens the ledger, reads its configuration block, uses that block to create the ledger's blockchain, and initializes the blockchain.

#### getCurrConfigBlockFromLedger

Reads the blockchain's configuration block from the ledger.

* Retrieves basic blockchain information from the ledger.
* Calls `GetBlockByNumber` to retrieve the last block.
* Extracts the index of the latest configuration block from the last block's metadata.
* Calls `GetBlockByNumber` to retrieve and return the latest configuration block.

#### createChain

Creates a `chain` from the ledger and block configurations and adds it to the local `chains` map.

It initializes `chainSupport` and `commiter` in sequence, then combines them with the configuration block to construct the `chain` struct. This process also initializes the peer-to-peer gossip protocol and configures event handlers.
