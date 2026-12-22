#### lscc.go

> Source version: Fabric 1.4 and earlier

LSCC (Lifecycle System Chaincode) manages the whole chaincode lifecycle.

The `Invoke()` method performs different operations depending on the first argument. Except for install, deploy, and upgrade, each operation has an alias that does the same thing.

| Operation | Arguments (not including the operation name) |
| -- | -- |
| install | 1. ChaincodeDeploymentSpec or a signed package |
| deploy <br> upgrade | 1. channel ID <br> 2. ChaincodeDeploymentSpec <br> 3. endorsement policy (optional) <br> 4. escc (optional) <br> 5. vscc (optional) <br> 6. private data collection configuration (optional; the channel must enable the PrivateChannelData capability) |
| getid (ChaincodeExists) <br> getdepspec (GetDeploymentSpec) <br> getccdata (GetChaincodeData) | 1. channel ID <br> 2. chaincode name |
| getchaincodes (GetChaincodes) <br> getinstalledchaincodes (GetInstalledChaincodes) | None |
| GetCollectionsConfig (getcollectionsconfig) | 1. chaincode name |

#### install

* Checks that the signed proposal satisfies the Admins policy of the local MSP, that is, that the requester is an admin of the organization that owns the peer.
* Calls `executeInstall()`, which does the following:
  * Checks that the chaincode name and version are valid and that the name is not the name of a system chaincode.
  * Extracts CouchDB index definitions from the package and applies them to the channels where the chaincode is instantiated.
  * Writes the package to the peer's file system.

#### deploy

Instantiates a chaincode. lscc is a system chaincode, so the endorser does not check the channel's Writers policy for these proposals (see [endorser.go](../../endorser/endorser_go.md)). At endorsement, the instantiation policy described below controls who may instantiate.

* Uses defaults for arguments that are left out. The default endorsement policy requires a signature from a member of any organization in the channel. The defaults for escc and vscc are `escc` and `vscc`. These two arguments are the names of the endorsement and validation plugins, which are configured by endorsers and validators under `peer.handlers` in core.yaml.
* Checks that the chaincode name and version are valid, and reads the package of the chaincode from the peer's file system. The chaincode must therefore already be installed on the endorsing peer.
* Calls `executeDeploy()`, which does the following:
  * Checks that the chaincode has not been instantiated on the channel.
  * Checks that the signer of the proposal satisfies the instantiation policy. A signed package uses the policy given in the package. For other packages, an admin of any organization in the channel may instantiate the chaincode by default.
  * Writes the ChaincodeData to the state of lscc with the chaincode name as the key, and also writes the private data collection configuration.

lscc only records the chaincode definition. The endorser starts the chaincode and runs `Init()`.

#### upgrade

This works like deploy, except for the following:

* The chaincode must already be instantiated, and the new version must differ from the current one.
* The signer of the proposal must satisfy the instantiation policies of both the current version and the new version.
* The private data collection configuration can be updated only if the channel enables the CollectionUpgrade capability.
* It sets a chaincode event named upgrade.

#### getid, getdepspec, and getccdata

By default, the requester must satisfy the channel's Readers policy. The chaincode must already be instantiated.

* getid returns the chaincode name.
* getdepspec returns the serialized ChaincodeDeploymentSpec.
* getccdata returns the serialized ChaincodeData.

#### getchaincodes and getinstalledchaincodes

* getchaincodes returns all chaincodes instantiated on the channel. By default, the requester must satisfy the channel's Readers policy.
* getinstalledchaincodes returns all chaincodes installed on the peer. The requester must satisfy the Admins policy of the local MSP.

#### GetCollectionsConfig

Returns the private data collection configuration of a chaincode. By default, the requester must satisfy the channel's Readers policy.
