## node

> Source version: Fabric 1.4 and earlier

Handles the `peer node` subcommands.

* start starts the peer.
* status displays the peer's status.
* reset resets the ledgers of all channels to the genesis block. The peer must be stopped first.
* rollback rolls the ledger of one channel back to a given block. The peer must be stopped first.

## Starting the Service

`serve()` initializes the components in order and starts the gRPC services. For the steps and their order, see [start.go](start_go.md).

## Checking the Status

`status()` sends a signed request to the admin service of the peer and prints the status it returns. See [status.go](status_go.md).

## Stopping the Service

1.4.12 no longer has a stop subcommand. To stop the peer, send SIGINT or SIGTERM to its process.
