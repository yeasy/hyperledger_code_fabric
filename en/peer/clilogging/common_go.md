### common.go

> Source version: Fabric 1.4 and earlier

Common functions for clilogging.

#### InitCmdFactory

Initializes the LoggingCmdFactory command factory. It holds an AdminClient for communicating with the peer and a function that wraps requests in signed envelopes.

#### checkLoggingCmdParams

Validates the command arguments. revertlevels and getlogspec take no arguments. The other subcommands need at least one, and setlevel also needs a valid log level.
