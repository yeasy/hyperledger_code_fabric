## Approving and Committing a Chaincode Definition

> Source version: Fabric v3.1.5

Earlier versions made chaincode available on a channel with a single step, instantiation. Since v2.0, each organization approves the chaincode definition separately, and the definition is then committed to the channel. **Under the default policy, no single organization can decide which chaincode a channel runs.**

For packaging and installation, see [Packaging and Installing Chaincode](cc_install.md).

### The Chaincode Definition

The chaincode definition is what the organizations agree on. It contains:

* The name and version
* The sequence number, which starts at 1 and increases by 1 with each update
* The endorsement policy, which refers to `/Channel/Application/Endorsement` by default
* The private data collections
* The endorsement and validation plugins
* Whether initialization is required

The package ID is not part of the definition. Each organization specifies its own when it approves.

### Approving

Each organization runs this once:

```bash
peer lifecycle chaincode approveformyorg --channelID mychannel --name basic --version 1.0 --sequence 1 --package-id <package ID> -o orderer.example.com:7050
```

`internal/peer/lifecycle/chaincode/approveformyorg.go#ApproverForMyOrg.Approve()` collects endorsements, submits the transaction for ordering and, by default, waits for it to be committed.

On the peer, `core/chaincode/lifecycle/lifecycle.go#ExternalFunctions.ApproveChaincodeDefinitionForOrg()` checks the sequence number, which must be 1 higher than the current one or equal to it. If it is equal, the definition must match the committed one. The function then writes the definition and the package ID to the implicit private data collection of the organization, `_implicit_org_<MSP ID>`. As a result:

* Only the peers of this organization store the original data. Other organizations see only hashes.
* Only this organization needs to endorse.
* One approval is enough, because all peers of the organization receive the result.

An organization that does not intend to run the chaincode can approve without a package ID.

### Checking

```bash
peer lifecycle chaincode checkcommitreadiness --channelID mychannel --name basic --version 1.0 --sequence 1
```

`ExternalFunctions.CheckCommitReadiness()` hashes the given definition, compares it with the hashes in each organization's collection, and reports whether each organization has approved **the same definition**. If the result for an organization is false, it has not approved a definition with this sequence number yet, or it approved different parameters. Add `--inspect` to see which items differ.

### Committing

Once enough organizations have approved, one of them commits the definition:

```bash
peer lifecycle chaincode commit --channelID mychannel --name basic --version 1.0 --sequence 1 -o orderer.example.com:7050 --peerAddresses peer0.org1.example.com:7051 --peerAddresses peer0.org2.example.com:9051
```

Specify peers of several organizations so that the command collects enough endorsements.

Each endorsing peer calls `core/chaincode/lifecycle/scc.go#Invocation.CommitChaincodeDefinition()`. It confirms that the sequence number is exactly 1 higher than the current one and that **its own organization has approved the same definition**. Otherwise it refuses to endorse.

Validation uses the `LifecycleEndorsement` policy of the channel, which by default requires endorsements from a majority of organizations. Each endorsement therefore stands for the consent of one organization, and satisfying the policy means that enough of them have approved.

If the transaction is valid, the definition is written to the public state of `_lifecycle`, where the whole channel can read it.

### Taking Effect

While the block is being committed, `core/chaincode/lifecycle/cache.go#Cache.HandleStateUpdates()` updates the local cache. If this organization has approved the definition and this peer has the package installed, the chaincode starts in the background.

An organization that has not approved cannot endorse for the chaincode, but its peers still validate and commit the related transactions. It can approve after the definition has been committed.

If the chaincode requires initialization, call each new version once with `--isInit` before any other transaction.

### Upgrading

To update a chaincode, approve and commit again with a new sequence number:

* **To change the code**, install the new package first and use a new version.
* **To change only the endorsement policy or the private data collections**, you do not need to install anything.

After the update, a peer stops the old package if no channel uses it any more. The peer does not start external chaincode services, so you have to stop those yourself.

### Differences from Earlier Versions

* **v2.5:** The process is the same, but `checkcommitreadiness` has no `--inspect` flag. Channels without the `V2_0` application capability still use `peer chaincode instantiate`.
* **v1.4:** One organization instantiates the chaincode. The identity of the submitter only has to satisfy the instantiation policy, which by default allows an admin of any organization on the channel. Other organizations do not need to approve.

**The old lifecycle was removed in v3.0.** Before upgrading peers to v3.x, enable the `V2_0` or `V2_5` application capability on every channel and redeploy all chaincode with the new lifecycle.

For the full v1.4 analysis, see the [`v1.4` branch](https://github.com/yeasy/hyperledger_code_fabric/blob/v1.4/en/process/cc_instantiate.md).
