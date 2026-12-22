### status.go

> 源码版本：Fabric 1.4 及更早版本

负责 `peer node status` 命令。

`status()` 通过 admin 服务获取 Peer 状态。请求是由本地 MSP 身份签名的信封（Envelope），签名者须是本地 MSP 的管理员。获取失败时，输出状态 UNKNOWN 并返回错误。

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
