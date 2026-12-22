### status.go

> Source version: Fabric 1.4 and earlier

Handles the `peer node status` command.

`status()` gets the peer's status through the admin service. The request is an envelope signed by the local MSP identity, and the signer must be an admin of the local MSP. If the request fails, the command prints the status UNKNOWN and returns the error.

```go
func status() (err error) {
	adminClient, err := common.GetAdminClient()
	// ...
	signer, err := common.GetDefaultSignerFnc()
	// ...
	localSigner := crypto.NewSignatureHeaderCreator(signer)
	wrapEnv := func(msg proto.Message) *common2.Envelope {
		env, err := utils.CreateSignedEnvelope(common2.HeaderType_PEER_ADMIN_OPERATION, "", localSigner, msg, 0, 0)
		// ...
		return env
	}

	status, err := adminClient.GetStatus(context.Background(), wrapEnv(&pb.AdminOperation{}))
	if err != nil {
		logger.Infof("Error trying to get status from local peer: %s", err)
		err = fmt.Errorf("Error trying to connect to local peer: %s", err)
		fmt.Println(&pb.ServerStatus{Status: pb.ServerStatus_UNKNOWN})
		return err
	}
	fmt.Println(status)
	return nil
}
```
