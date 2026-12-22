#### lccc.go

> Source version: Fabric 1.4 and earlier

LSCC (Lifecycle System Chaincode) manages the entire chaincode lifecycle.

Invoke supports INSTALL, DEPLOY (which means instantiation), UPGRADE, GETCCINFO, GETDEPSPEC, GETCCDATA, GETCHAINCODES, and GETINSTALLEDCHAINCODES.

| Operation | Arguments |
| -- | -- |
| INSTALL | 1.ChaincodeDeploymentSpec |
| DEPLOY <br> UPGRADE | 1.chainName <br> 2.ChaincodeDeploymentSpec <br> 3.SignaturePolicyEnvelope (endorsement policy) <br> 4.escc <br> 5.vscc|
| GETCCINFO <br> GETDEPSPEC <br> GETCCDATA | 1.chainName <br> 2.ccName |
| GETCHAINCODES <br> GETINSTALLEDCHAINCODES | None |

##### INSTALL

- Verifies that an admin node signed `SignedProposal` by passing `ADMINS` to the check.
- executeInstall()
    - Checks that the chaincode name and version are valid and contain no illegal characters.
    - Writes `ccPackage` to the file system.

#### DEPLOY

- Checks the arguments and supplies defaults for empty values. The default policy requires a signature from any one member. The defaults for `escc` and `vscc` are the system's `escc` and `vscc`. Custom chaincodes are not yet supported because a later check requires the specified chaincodes to be system chaincodes. The set of system chaincodes is currently fixed and cannot be extended dynamically.
- executeDeploy()
    - Checks that the chaincode name and version are valid and contain no illegal characters. (TODO: Check the access control list, or ACL.)
    - Checks whether the chaincode already exists, meaning it has already been instantiated.
    - Retrieves `ccPackage` and converts it to `ChaincodeData`.
    - Verifies the instantiation policy. A `ccPackage` can be built from source or supplied directly at installation. A package supplied directly may be signed. A signed `ccPackage` specifies an instantiation policy that allows only designated identities to instantiate the chaincode. By default, any `ADMIN` node can instantiate an unsigned `ccPackage`. The usual `install` command builds an unsigned `ccPackage` from a locally supplied path and arguments.
    - `createChaincode()` checks whether the specified `escc` and `vscc` are system chaincodes, which is why custom endorsement and validation chaincodes are not yet supported. Finally, it calls `putState()` with the chaincode name as the key and the serialized `ChaincodeData` as the value.

#### UPGRADE

- Follows the same steps as DEPLOY, with an additional check that the new version number differs from the old one. See DEPLOY.

#### GETCCINFO GETDEPSPEC GETCCDATA

- Checks the channel's `Readers` policy to determine whether the caller has read access.
- Checks whether the chaincode has been instantiated. If so, it returns the information requested by the named function.
- GETCCINFO returns the chaincode name after successfully retrieving `ChaincodeData`.
- GETDEPSPEC returns the serialized `ChaincodeDeploymentSpec`.
- GETCCDATA returns the serialized `ChaincodeData`.

#### GETCHAINCODES GETINSTALLEDCHAINCODES

- Checks whether the caller is an `ADMIN` node.
- GETCHAINCODES returns all instantiated chaincodes by running a range query over LSCC's state.
- GETINSTALLEDCHAINCODES returns all chaincodes installed on the node, whether instantiated or not.
