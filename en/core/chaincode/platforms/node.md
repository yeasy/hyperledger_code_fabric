#### Node Chaincode Platform

> Source version: Fabric 1.4 and earlier

##### ValidateDeploymentSpec
Node.js chaincode must have a `package.json` file in its root directory. Starting the chaincode requires the `npm install` and `npm start` commands, so deployment through the SDK includes a validation step that checks for `package.json` in the root directory.

##### GetDeploymentPayload
Packages all files in the chaincodePath directory except `node_modules` into a tar archive.

##### GenerateDockerfile
Uses hyperledger/fabric-ccenv to build the chaincode runtime image. This step copies the chaincode to `/usr/local/src`. After successful deployment (instantiation), the deployed chaincode is available in `/usr/local/src`.

##### GenerateDockerBuild
Builds `binpackage.tar`, which contains all chaincode source files and dependencies (node_modules).
`cp -R /chaincode/input/src/* /chaincode/output && cd /chaincode/output && npm install -production`
