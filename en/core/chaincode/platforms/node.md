#### Node Chaincode Platform

> Source version: Fabric 1.4 and earlier

##### ValidateCodePackage

Checks the packaged code. It skips the check if the package is empty. Files may only be in the src or META-INF directory and must not be executable. The package must contain `src/package.json`, which is the `package.json` file in the chaincode's root directory. Building the image runs `npm install` and starting the chaincode runs `npm start`, and both need this file.

##### GetDeploymentPayload

Packages all files under the chaincode path, except `node_modules`, as .tar.gz data.

##### GenerateDockerfile

Uses the image set by `chaincode.node.runtime` (fabric-baseimage in the sample configuration) as the base image and unpacks `binpackage.tar` into `/usr/local/src`. After the chaincode is instantiated, its files can be found in that directory of the container.

##### GenerateDockerBuild

Runs the following command in the build container to install the dependencies, and packages the chaincode source and its dependencies (node_modules) as `binpackage.tar`.

```bash
cp -R /chaincode/input/src/. /chaincode/output && cd /chaincode/output && npm install --production
```
