#### main.go

> Source version: Fabric 1.4 and earlier

cryptogen supports the following commands:

| Command | Purpose |
| --- | --- |
| `generate` | Generates keys and certificates in the directory specified by `--output` (crypto-config by default) |
| `extend` | Generates keys and certificates for organizations, nodes, and users added to the existing network in the `--input` directory |
| `showtemplate` | Prints the default configuration template |
| `version` | Prints version information |

Both `generate` and `extend` take a configuration file through `--config` and use the default configuration if none is specified.

##### generate

The generate() function performs the following steps:

* Calls getConfig() to read the specified configuration file or the default configuration.
* Calls renderOrgSpec() and generatePeerOrg() for each peer organization in turn.
* Calls renderOrgSpec() and generateOrdererOrg() for each orderer organization in turn.

renderOrgSpec() applies the templates to determine the hostname, certificate common name (CN), and SANs of each node and CA in the organization.

##### Peer Organizations

generatePeerOrg() generates the following directory structure for each peer organization. All keys use ECDSA P-256.

```text
peerOrganizations
└── org1.example.com
    ├── ca                        # Organization CA's self-signed root certificate and private key
    ├── tlsca                     # TLS CA's self-signed root certificate and private key
    ├── msp                       # Organization's MSP, with no private key
    │   ├── admincerts            # Organization administrator's certificate
    │   ├── cacerts               # Organization CA's root certificate
    │   └── tlscacerts            # TLS CA's root certificate
    ├── peers
    │   └── peer0.org1.example.com
    │       ├── msp
    │       │   ├── admincerts    # Organization administrator's certificate
    │       │   ├── cacerts       # Organization CA's root certificate
    │       │   ├── keystore      # Node's private signing key
    │       │   ├── signcerts     # Node's identity certificate, issued by the organization CA
    │       │   └── tlscacerts    # TLS CA's root certificate
    │       └── tls
    │           ├── ca.crt        # TLS CA's root certificate
    │           ├── server.crt    # Node's TLS certificate, issued by the TLS CA
    │           └── server.key    # Node's TLS private key
    └── users
        ├── Admin@org1.example.com
        └── User1@org1.example.com
```

User directories have the same structure as node directories. However, admincerts holds the user's own certificate, and the TLS certificate and private key are named client.crt and client.key.

If EnableNodeOUs is set, the admincerts directories are empty. A config.yaml file is added to each msp directory, and the OU in a certificate distinguishes client, peer, admin, and orderer identities.

GenerateVerifyingMSP() generates the organization's MSP. generateNodes() calls GenerateLocalMSP() to generate the msp and tls directories for nodes and users.

##### Orderer Organizations

The process is similar to that for peer organizations. The results are written to the ordererOrganizations directory, with nodes in the orderers subdirectory and Admin as the only user.
