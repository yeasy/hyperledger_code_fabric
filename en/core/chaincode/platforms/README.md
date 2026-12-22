### platforms

> Source version: Fabric 1.4 and earlier

This package primarily provides methods for packaging chaincode when building container images.

Fabric v1.1 supports the following types: car, golang, node, and java.

The package defines the Platform interface.

```go
type Platform interface {
	ValidateSpec(spec *pb.ChaincodeSpec) error
	ValidateDeploymentSpec(spec *pb.ChaincodeDeploymentSpec) error
	GetDeploymentPayload(spec *pb.ChaincodeSpec) ([]byte, error)
	GenerateDockerfile(spec *pb.ChaincodeDeploymentSpec) (string, error)
	GenerateDockerBuild(spec *pb.ChaincodeDeploymentSpec, tw *tar.Writer) error
}
```

ValidateSpec validates a chaincodeSpec.
ValidateDeploymentSpec validates the deploymentSpec during deployment, corresponding to Client.install in the SDK and the install transaction in lscc. The SDK constructs and supplies this deploymentSpec.
GetDeploymentPayload uses the chaincodePath specified at deployment time to package all files in the chaincodePath directory into a tar archive.
GenerateDockerfile determines the chaincode runtime from the deploymentSpec (hyperledger/fabric-ccenv for go and node, hyperledger/fabric-javaenv for java) and constructs the Dockerfile for building the Docker image.
GenerateDockerBuild builds the chaincode using gradle build for java and npm install for node.

All supported types implement the Platform interface.
