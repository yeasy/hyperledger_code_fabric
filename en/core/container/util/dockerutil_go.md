#### dockerutil.go

> Source version: Fabric 1.4 and earlier

* NewDockerClient creates a Docker client from the `vm.endpoint` and `vm.docker.tls` settings.
* GetDockerfileFromConfig reads the given image setting and replaces variables in it, such as $(DOCKER\_NS) and $(ARCH).
