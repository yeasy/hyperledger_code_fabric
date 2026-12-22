## channel

> Source version: Fabric 1.4 and earlier

Includes commands such as create, fetch, join, and list.

All commands first call InitCmdFactory to initialize the required EndorserClient or OrdererClient.

* create creates a channel. It builds an Envelope from the configuration transaction file at the specified path or from the default configuration, sends it to the orderer, and writes the new channel's genesis block to the local file chainID.block.
* fetch retrieves the genesis block of the specified channel from the orderer and writes it to the local file chainID.block.
* join adds a peer to a channel. It reads the local block file, generates a JoinChain transaction specification for cscc, and wraps it in a ChaincodeInvocationSpec. It then creates and signs a proposal of type CONFIG and sends it to the peer through EndorserClient.
* list lists all channels the peer has joined. It generates a GetChannels transaction specification for cscc and wraps it in a ChaincodeInvocationSpec. It then creates and signs a proposal of type ENDORSER_TRANSACTION and sends it to the peer through EndorserClient.


The following table shows which arguments each subcommand supports.

| Command | -b Block file path |-c chainID| -f Configuration transaction file path | -o Orderer | --tls | --cafile TLS certificate path |
| -- | -- | -- | -- | -- | -- | -- |
| create | Unsupported | Required | Optional | Required | Optional | Optional |
| fetch| Unsupported | Required | Unsupported | Required | Optional | Optional |
| join | Required | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported |
| list | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported |
