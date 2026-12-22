#### dockercontroller.go

> Source version: Fabric 1.4 and earlier

This file defines an abstraction for a Docker host.

The main struct is:

```go
type DockerVM struct {
	id string
}
```

It supports the following methods:
* Deploy builds an image from the supplied tar.gz file.
* Destroy deletes an image.
* Start starts a Docker container. The container name combines the network ID, peer ID, and chaincode name (a hash string). The method reads hostconfig settings from the configuration.
* Stop stops a Docker container.
