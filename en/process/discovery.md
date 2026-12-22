## Service Discovery

> Source version: Fabric v3.1.5

Before submitting a transaction, a client needs to know which peers exist and which should endorse it. This changes as peers come and go, chaincodes are upgraded and configurations are updated, so it does not belong in the client configuration. **Service discovery computes the answer on request from the current configuration, policies and online peers of the channel.**

Applications that use the [Gateway](cc_invoke.md) do not need to call service discovery. The Gateway uses it inside the peer.

### Query Types

`discovery/service.go#Service.Discover()` handles requests. One request can contain several queries:

| Query | Function | Result |
|---|---|---|
| Channel configuration | `configQuery()` | The MSPs of the organizations and the orderer addresses |
| Channel members | `channelMembershipResponse()` | Online peers on the channel |
| Endorsing peers | `chaincodeQuery()` | Combinations of peers that satisfy the endorsement policy |
| Local members | `localMembershipResponse()` | All peers known to this peer, on any channel |

Information about peers comes from gossip, so the [gossip configuration](gossip.md) directly affects the results. A peer without an `externalEndpoint` does not appear in results for other organizations.

### Access Control

`Service.processQuery()` checks the requester before handling a query:

* **Channel queries** must satisfy the `/Channel/Application/Writers` policy.
* **Local queries** are open only to administrators of the peer's organization by default. If `peer.discovery.orgMembersAllowedAccess` is true, members of the organization can use them too.

With TLS on, the request must also contain the hash of the client's TLS certificate, and it must match the connection. This prevents someone else from reusing an intercepted request. **Clients must therefore connect with mutual TLS.**

Checking signatures is expensive, so `discovery/authcache.go` caches the results. A channel configuration update clears the cache of that channel.

A missing channel and missing permission both return `access denied`. The reason is only in the peer log.

### Computing an Endorsement Plan

![Computing an endorsement plan](_images/discovery_endorsers.svg)

`discovery/endorsement/endorsement.go#endorsementAnalyzer.PeersForEndorsement()` computes a plan from a description of the call (ChaincodeInterest): the chaincodes to invoke, the private data collections involved and any key-level endorsement policies.

#### Filtering Peers

`peersByCriteria()` finds the peers that have joined the channel. If the transaction reads private data, the organization of each peer must also have access to the collection. Peers that are offline are then removed.

#### Combining Policies

`computePrincipalSets()` gets all the endorsement policies involved, expands each one into the combinations of identities that satisfy it, and merges them. If a transaction calls several chaincodes, the result satisfies the policies of all of them.

#### Creating Layouts

`computeEndorsementResponse()` finds which identity conditions each peer satisfies and produces two results:

* **Groups** (EndorsersByGroups): The peers in a group are interchangeable.
* **Layouts:** Each layout lists how many peers are needed from each group.

For the endorsement policy `OR(AND(Org1, Org2), AND(Org1, Org3))`, the result is:

```
Groups:   G1 = peers of Org1, G2 = peers of Org2, G3 = peers of Org3
Layout 1: 1 from G1, 1 from G2
Layout 2: 1 from G1, 1 from G3
```

Finally, `filterOutUnsatisfiedLayouts()` removes the layouts without enough peers. Only peers with the chaincode installed are counted.

### How the Gateway Uses It

The Gateway calls these functions directly rather than through the gRPC interface. `internal/pkg/gateway/registry.go#registry.endorsementPlan()` gets the plan and prefers peers with a higher block height. If a peer fails to endorse, another one from the same group is used. If the group has no more peers, another layout is used.

A client does not have to say in advance which chaincodes and collections it will use. The Gateway first simulates the transaction on one peer and takes this information from the result. A client that calls service discovery directly must provide all of it, or the plan may not satisfy the endorsement policies.

### Querying from the Command Line

The `discover` command sends queries directly, which is useful for checking a network:

```bash
discover --configFile conf.yaml endorsers --channel mychannel \
  --server peer0.org1.example.com:7051 --chaincode mycc
```

Replace `endorsers` with `peers` or `config` to query the members or the configuration. First save the identity and TLS certificates to the configuration file with the `saveConfig` subcommand.

### Common Errors

| Error | Cause |
|---|---|
| `access denied` | The signer does not satisfy the policy, or the channel name is wrong |
| `no peer combination can satisfy the endorsement policy` | Peers of the required organizations are offline, or are not visible because of the gossip configuration |
| `required chaincodes are not installed on sufficient peers` | The peers are online, but the chaincode is not installed or approved |
| `client didn't send a TLS certificate` | The client did not use mutual TLS |

The first three are usually not caused by service discovery itself. Start with `discover peers` to see which peers are visible and which chaincodes they have.

### Differences from Earlier Versions

* **v2.5:** The implementation is essentially the same.
* **v1.4:** Service discovery exists, but there is no Gateway, so client SDKs call it. Key-level endorsement policies are not supported.
