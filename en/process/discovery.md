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
| Local members | `localMembershipResponse()` | All online peers known to this peer, on any channel |

Information about peers comes from gossip, so the [gossip configuration](gossip.md) directly affects the results. A peer without an `externalEndpoint` does not appear in any result or endorsement plan, even for its own organization.

### Access Control

`Service.processQuery()` checks the requester before handling a query:

* **Channel queries** must satisfy the `/Channel/Application/Writers` policy.
* **Local queries** are open only to administrators of the peer's organization by default. If `peer.discovery.orgMembersAllowedAccess` is true, members of the organization can use them too.

`validateStructure()` can also check the hash of the client's TLS certificate in the request, to prevent someone else from reusing an intercepted request. In v3.1.5, however, `NewService()` does not keep the TLS setting, so **this check never runs**. Only `peer.tls.clientAuthRequired` decides whether clients need a TLS certificate.

Checking signatures is expensive, so `discovery/authcache.go` caches the results. A channel configuration update clears the cache of that channel.

A missing channel and missing permission both return `access denied`. The reason is only in the peer log.

### Computing an Endorsement Plan

The diagram uses the policy `OR(AND(Org1, Org2), AND(Org1, Org3))` as an example and shows how peers and the policy produce layouts.

![Computing endorsement layouts from live peers and the policy](_images/discovery_endorsers.svg)

`discovery/endorsement/endorsement.go#endorsementAnalyzer.PeersForEndorsement()` computes a plan from a description of the call (ChaincodeInterest): the chaincodes to invoke, the private data collections involved and any key-level endorsement policies.

#### Filtering Peers

`peersByCriteria()` finds the peers that have joined the channel. If the transaction reads private data, the organization of each peer must also have access to the collection. Peers that are offline are then removed.

#### Combining Policies

`computePrincipalSets()` gets all the endorsement policies involved, expands each one into the combinations of identities that satisfy it, and merges them. If a transaction calls several chaincodes, the result satisfies the policies of all of them.

#### Creating Layouts

`computeEndorsementResponse()` finds which identity conditions each peer satisfies and produces two results:

* **Groups** (EndorsersByGroups): The peers in a group are interchangeable.
* **Layouts:** Each layout lists how many peers are needed from each group.

For the endorsement policy `OR(AND(Org1, Org2), AND(Org1, Org3))`, the result looks like this:

```text
Groups:   G1 = peers of Org1, G2 = peers of Org2, G3 = peers of Org3
Layout 1: 1 from G1, 1 from G2
Layout 2: 1 from G1, 1 from G3
```

Finally, `filterOutUnsatisfiedLayouts()` removes the layouts without enough peers. Only peers that have installed and approved all the chaincodes involved are counted.

### How the Gateway Uses It

The Gateway calls these functions directly rather than through the gRPC interface. `internal/pkg/gateway/registry.go#registry.endorsementPlan()` gets the plan and prefers peers with a higher block height. If a peer fails to endorse, another one from the same group is used. If the group has no more peers, another layout is used.

This applies to submitting transactions. For queries, the Gateway simply chooses one peer.

A client normally does not have to say in advance which chaincodes and collections it will use. The Gateway first simulates the transaction on one peer and takes this information from the result. In the following cases, the Gateway returns an error, and the client must retry with the endorsing organizations specified. The Gateway then does not compute a plan, and the client is responsible for satisfying the endorsement policy:

* The transaction has transient data, and the organization of the Gateway has no available endorser.
* The transaction has transient data, and the endorsement policy needs organizations that are not members of the collection.

A client that calls service discovery directly must provide all of it, or the plan may not satisfy the endorsement policies.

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
| `no peer combination can satisfy the endorsement policy` | Peers of the required organizations are offline, are not visible because of the gossip configuration, or have no access to a collection involved |
| `required chaincodes are not installed on sufficient peers` | The peers are online, but the chaincode is not installed or approved |

A client that calls service discovery directly does not see the last two texts. It receives only `failed constructing descriptor for ...`, and the reason is in the peer log. When a transaction is submitted through the Gateway, the error starts with `no combination of peers can be derived which satisfy the endorsement policy`, followed by the reason.

These errors are usually not caused by service discovery itself. Start with `discover peers` to see which peers are visible and which chaincodes they have.

### Differences from Earlier Versions

* **v2.5:** The implementation is essentially the same.
* **v1.4:** Service discovery exists, but there is no Gateway, so client SDKs call it. Service discovery does not take key-level endorsement policies into account.
