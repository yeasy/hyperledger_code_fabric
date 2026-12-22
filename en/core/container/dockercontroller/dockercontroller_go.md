#### dockercontroller.go

> Source version: Fabric 1.4 and earlier

The DockerVM structure implements the VM interface and manages chaincode containers through the Docker daemon.

```go
type DockerVM struct {
	getClientFnc getClient
	PeerID       string
	NetworkID    string
	BuildMetrics *BuildMetrics
}
```

It supports the following methods.

* Start removes any old container with the same name, then creates and starts a new one. If the image does not exist, it builds the image first. Before starting the container, it uploads files such as TLS certificates to it.
* Stop stops, kills, and removes the container, in that order. Parameters can skip the last two steps. The image is kept.
* Wait waits for the container to exit and returns the exit code.
* HealthCheck checks whether the Docker daemon can be reached.

A container name has the form "network ID-peer ID-chaincode name-version". The image name adds the SHA-256 hash of that name and is converted to lowercase. Container options such as resource limits are read from `vm.docker.hostConfig` in core.yaml.
