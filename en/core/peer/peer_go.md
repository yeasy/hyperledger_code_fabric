### peer.go

> Source version: Fabric 1.4 and earlier

Manages the channels that a peer has joined, which the code calls chains. It creates and restores channels, and it holds each channel's ledger, configuration, and other resources for use by other modules.

#### Main Structures

chainSupport holds the resources of a channel, including its configuration and ledger.

```go
type chainSupport struct {
	bundleSource *channelconfig.BundleSource
	channelconfig.Resources
	channelconfig.Application
	ledger ledger.PeerLedger
}
```

Its main methods are:

* Apply validates a new channel configuration. If it is valid, Apply updates the current configuration and notifies gossip and other modules. It panics if the peer does not support a capability required by the configuration.
* Ledger returns the channel's ledger.
* GetMSPIDs returns the MSP IDs of the application organizations in the channel.
* Sequence returns the sequence number of the current configuration.
* Reader returns a reader for the ledger, which the deliver service uses.
* Errored always returns nil on a peer, which means that it never reports an error.

All channels are kept in the chains variable, keyed by channel ID.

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

Called when `peer node start` starts the peer. It restores all channels that the peer has joined from the local ledgers.

* Creates a semaphore that limits how many transactions are validated in parallel. `peer.validatorPoolSize` sets the limit, which defaults to the number of CPUs.
* Initializes the ledger manager and gets the IDs of all ledgers.
* For each ledger, opens it, reads the latest configuration block, calls `createChain()` to create the channel, and deploys the system chaincodes on the channel. If a channel fails, it logs the error and moves on to the next one.

#### CreateChainFromBlock

Called when the peer joins a new channel. It creates a ledger from the genesis block and then calls `createChain()`.

#### getCurrConfigBlockFromLedger

Reads the latest configuration block from the ledger.

* Gets the last block from the ledger.
* Gets the number of the latest configuration block from the metadata of that block, and then gets the configuration block.

#### createChain

Creates a channel from a ledger and a configuration block as follows.

* Read the channel configuration from the state database. Peers earlier than v1.1 did not save the configuration there, so if it is not found, extract it from the configuration block.
* Create the chainSupport and register callbacks that run when the configuration changes. They update gossip, the TLS root certificates, the MSP, and so on.
* Create the transaction validator (TxValidator) and the committer (Committer).
* Open the transient store, which holds private data that has not been committed yet.
* Call `InitializeChannel()` of the gossip service to start sharing and fetching blocks in the channel.
* Add the channel to chains.
