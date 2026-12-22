### commonutils.go

> Source version: Fabric 1.4 and earlier

Main functions:

Decode a byte slice into a Payload: UnmarshalPayload([]byte)
	Returns: *cb.Payload, err

Decode a byte slice into an Envelope: UnmarshalEnvelope([]byte)
	Returns: *cb.Envelope, err

Extract the Envelope at the specified index in a block: ExtractEnvelope(*cb.Block, int)
	Returns: *cb.Envelope, err

Extract the Payload from an Envelope: ExtractPayload(*cb.Envelope)
	Returns: *cb.Payload, err

Decode a byte slice into a ChannelHeader: UnmarshalChannelHeader([]byte)
	Returns: *cb.ChannelHeader, err

Decode a byte slice into a ChaincodeID: UnmarshalChaincodeID([]byte)
	Returns: *cb.ChaincodeID, err

Sign a message: SignOrPanic(*LocalSigner, []byte)
	Returns: []byte
	Note: The Sign() method of LocalSigner actually returns the original data unchanged.

Determine whether a block contains a configuration update transaction: IsConfigBlock(*cb.Block)
	Returns: bool
	How it works: Extract the first Envelope from the block, extract its Payload, decode the ChannelHeader, and check its type.

Other functions create new ChannelHeader and SignatureHeader instances, among other things.
