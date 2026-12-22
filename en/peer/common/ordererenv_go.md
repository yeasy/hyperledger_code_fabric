### ordererenv.go

> Source version: Fabric 1.4 and earlier

Handles the orderer-related command-line options.

#### SetOrdererEnv

Writes the orderer options passed on the command line to the `orderer.*` settings in viper, where `configFromEnv()` reads them.

#### AddOrdererFlags

Adds the orderer-related options to a command, such as `-o`, `--tls`, and `--cafile`.
