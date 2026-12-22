### platforms

> Source version: Fabric 1.4 and earlier

Checks and packages chaincode written in different languages and generates Docker images for it. It supports four types: car, golang, node, and java. All of them implement the Platform interface.

```go
type Platform interface {
	Name() string
	ValidatePath(path string) error
	ValidateCodePackage(code []byte) error
	GetDeploymentPayload(path string) ([]byte, error)
	GenerateDockerfile() (string, error)
	GenerateDockerBuild(path string, code []byte, tw *tar.Writer) error
	GetMetadataProvider(code []byte) MetadataProvider
}
```

The client calls ValidatePath and GetDeploymentPayload when it packages a chaincode. The peer calls GenerateDockerfile and GenerateDockerBuild when it builds a chaincode image.

* ValidatePath checks whether the chaincode path is valid.
* ValidateCodePackage checks the packaged code, for example whether the file paths and permissions are allowed.
* GetDeploymentPayload packages the source code under the chaincode path and returns the packaged data.
* GenerateDockerfile generates the Dockerfile of the chaincode image. The base image is set by `chaincode.<language>.runtime` in core.yaml. In the sample configuration, golang and car use fabric-baseos, node uses fabric-baseimage, and java uses fabric-javaenv.
* GenerateDockerBuild compiles the chaincode or installs its dependencies in a build container and writes the result to binpackage.tar. For example, it runs `go build` for golang chaincode and `npm install` for node chaincode. java uses fabric-javaenv as the build container. The other types use the image set by `chaincode.builder`, which is fabric-ccenv in the sample configuration.
* GetMetadataProvider returns an object that reads metadata, such as CouchDB indexes, from the chaincode package.
