### commonutils.go

> Source version: Fabric 1.4 and earlier

The main functions are:

| Function | Purpose | Returns |
| --- | --- | --- |
| `UnmarshalPayload([]byte)` | Decodes a byte slice into a Payload | `*cb.Payload, error` |
| `UnmarshalEnvelope([]byte)` | Decodes a byte slice into an Envelope | `*cb.Envelope, error` |
| `ExtractEnvelope(*cb.Block, int)` | Extracts the Envelope at the specified index in a block | `*cb.Envelope, error` |
| `ExtractPayload(*cb.Envelope)` | Extracts the Payload from an Envelope | `*cb.Payload, error` |
| `UnmarshalChannelHeader([]byte)` | Decodes a byte slice into a ChannelHeader | `*cb.ChannelHeader, error` |
| `UnmarshalChaincodeID([]byte)` | Decodes a byte slice into a ChaincodeID | `*pb.ChaincodeID, error` |
| `SignOrPanic(crypto.LocalSigner, []byte)` | Signs a message and panics on error | `[]byte` |
| `IsConfigBlock(*cb.Block)` | Determines whether a block is a configuration block | `bool` |

IsConfigBlock parses the ChannelHeader of the first Envelope in the block and returns true if its type is CONFIG or ORDERER_TRANSACTION.

Other functions create structures such as ChannelHeader and SignatureHeader.
