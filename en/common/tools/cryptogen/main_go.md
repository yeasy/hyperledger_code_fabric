#### main.go

> Source version: Fabric 1.4 and earlier

The core logic is straightforward.

```go
//command line flags
var (
	app = kingpin.New("cryptogen", "Utility for generating Hyperledger Fabric key material")

	gen        = app.Command("generate", "Generate key material")
	outputDir  = gen.Flag("output", "The output directory in which to place artifacts").Default("crypto-config").String()
	configFile = gen.Flag("config", "The configuration template to use").File()

	showtemplate = app.Command("showtemplate", "Show the default configuration template")
)

func main() {
	kingpin.Version("0.0.1")
	switch kingpin.MustParse(app.Parse(os.Args[1:])) {

	// "generate" command
	case gen.FullCommand():
		generate()

	// "showtemplate" command
	case showtemplate.FullCommand():
		fmt.Print(defaultConfig)
		os.Exit(0)
	}

}
```


##### generate

The command calls generate() to do most of the work.

* First, it calls getConfig() to read the local configuration or use the default configuration.
* It calls renderOrgSpec() and generatePeerOrg() for each peer organization in turn.
* It calls renderOrgSpec() and generateOrdererOrg() for each orderer organization in turn.

renderOrgSpec() parses the data for a specific organization from the template.

##### Peer Organizations
generatePeerOrg() generates the following directory structure for each peer organization.

peerOrganizations:
* org1 holds the files for the first organization. Each organization gets its own root certificate.
  * ca holds the organization's root certificate and corresponding private key file. By default, it uses elliptic curve (EC) cryptography, and the certificate is self-signed. All entities in the organization share this root certificate as their trust anchor.
  * msp holds the organization's identity information.
    * admincerts holds certificates that authenticate the organization's administrators.
    * cacerts holds the organization's root certificate.
    * keystore holds the organization's private key file for signing.
    * signcerts holds the certificate used to verify the organization's signatures.
  * peers holds the files for all peers in the organization.
    * peer1 holds the first peer's information, including both MSP and TLS certificates.
      * msp:
        * admincerts holds certificates that authenticate the organization's administrators.
        * cacerts holds the organization's root certificate.
        * keystore holds this peer's private identity key for signing.
        * signcerts holds the certificate used to verify this peer's signatures. The organization's root CA signs the certificate.
      * tls holds TLS certificates and private keys.
        * ca.crt is the organization's root certificate.
        * server.crt is the certificate used to verify this peer's signatures. The organization's root CA signs the certificate.
        * server.key is this peer's private identity key for signing.
  * users holds the identities of users in the organization.
    * Admin holds the administrator's information, including both MSP and TLS certificates.
      * msp:
        * admincerts holds the organization's root certificate, which serves as the administrator authentication certificate.
        * cacerts holds the organization's root certificate.
        * keystore holds this user's private identity key for signing.
        * signcerts holds the administrator's identity certificate, signed by the organization's root CA.
      * tls holds TLS certificates and private keys.
        * ca.crt is the organization's root certificate.
        * server.crt is the administrator's identity certificate, signed by the organization's root CA.
        * server.key is the administrator's private identity key for signing.
    * User1 holds the first user's information, including both MSP and TLS certificates.
      * msp:
        * admincerts holds the organization's root certificate, which serves as the administrator authentication certificate.
        * cacerts holds the organization's root certificate.
        * keystore holds this user's private identity key for signing.
        * signcerts holds the identity certificate used to verify this user's signatures. The organization's root CA signs the certificate.
      * tls holds TLS certificates and private keys.
        * ca.crt is the organization's root certificate.
        * server.crt is the identity certificate used to verify the user's signatures. The organization's root CA signs the certificate.
        * server.key is the user's private identity key for signing.
* org2
  * ...

Each entity (organization, node, or user) ultimately has an MSP that represents its identity. The MSP contains three types of certificates: certificates that authenticate administrators, root certificates of CAs the entity trusts, and the entity's own identity certificate for verifying signatures. It also contains the private signing key that corresponds to the entity's identity certificate.

GenerateVerifyingMSP() generates the organization's MSP information.

generateNodes generates the required MSP and TLS material for each entity. The organization's root CA signs the certificates, and all entities trust the organization's CA certificate as their root.

###### Orderer Organizations
The process is similar to that for peer organizations.
