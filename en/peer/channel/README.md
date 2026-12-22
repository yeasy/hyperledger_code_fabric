## channel

> Source version: Fabric 1.4 and earlier

Handles the `peer channel` subcommands.

* create creates a channel. It builds an envelope from the given configuration transaction file or from the default configuration, signs it, and sends it to the orderer. It then writes the genesis block of the new channel to a local file, `<channelID>.block` by default.
* fetch gets a given block of a channel: newest, oldest, config (the latest configuration block), or a block number. It writes the block to a local file, `<channelID>_<block>.block` by default. The block comes from the orderer if `-o` is given and from the peer otherwise.
* join adds a peer to a channel. It reads the local genesis block file and creates a proposal of type CONFIG that calls JoinChain on the system chaincode cscc.
* list lists all channels the peer has joined. It creates a proposal of type ENDORSER\_TRANSACTION that calls GetChannels on the system chaincode cscc.
* update signs a configuration update transaction and sends it to the orderer.
* signconfigtx adds a signature to a configuration update transaction file.
* getinfo gets blockchain information about a channel, including the height and the hash of the latest block.

The following table shows the main arguments of each subcommand.

| Command | -b Block file path | -c Channel ID | -f Configuration transaction file path | -o Orderer address | --tls | --cafile TLS root certificate path |
| -- | -- | -- | -- | -- | -- | -- |
| create | Unsupported | Required | Optional | Required | Optional | Optional |
| fetch | Unsupported | Required | Unsupported | Optional | Optional | Optional |
| join | Required | Unsupported | Unsupported | Ignored | Ignored | Ignored |
| list | Unsupported | Unsupported | Unsupported | Ignored | Ignored | Ignored |
| update | Unsupported | Required | Required | Required | Optional | Optional |
| signconfigtx | Unsupported | Unsupported | Required | Ignored | Ignored | Ignored |
| getinfo | Unsupported | Required | Unsupported | Ignored | Ignored | Ignored |

"Unsupported" means that the command reports an error if the argument is given. The last three columns are common arguments of `peer channel`. All subcommands accept them, and "Ignored" means that they have no effect. `--cafile` must be given when `--tls` is enabled.
