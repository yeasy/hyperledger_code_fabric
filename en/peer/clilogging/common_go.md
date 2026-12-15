### common.go

Common functions for clilogging.

#### InitCmdFactory

Initializes the LoggingCmdFactory command factory. The key step is to initialize an adminClient, a gRPC client that communicates with the peer.

#### checkLoggingCmdParams

Validates the logging command arguments.
