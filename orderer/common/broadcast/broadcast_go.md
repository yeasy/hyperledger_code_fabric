#### broadcast.go

> 源码版本：Fabric 1.4 及更早版本

Orderer 收到的 Broadcast 请求由 `orderer/common/server` 包中 server 结构的 `Broadcast(srv ab.AtomicBroadcast_BroadcastServer) error` 方法处理，该方法调用本包中 Handler 结构的 Handle 方法。

```go
type Handler struct {
	SupportRegistrar ChannelSupportRegistrar
	Metrics          *Metrics
}

func (bh *Handler) Handle(srv ab.AtomicBroadcast_BroadcastServer) error
```

Handle 方法循环从 srv 中读取消息，调用 ProcessMessage 方法处理并返回响应，直到客户端结束发送或出错。如果响应状态不是 SUCCESS，则发送响应后结束处理。

ProcessMessage 方法的处理过程如下。

##### 解析消息

首先解析消息，获取通道头部、是否为配置更新消息，以及对应的处理器。

```go
chdr, isConfig, processor, err := bh.SupportRegistrar.BroadcastChannelSupport(msg)
```

该调用最终执行 `orderer/common/multichannel` 包中 Registrar 结构的同名方法。

```go
func (r *Registrar) BroadcastChannelSupport(msg *cb.Envelope) (*cb.ChannelHeader, bool, *ChainSupport, error) {
	chdr, err := utils.ChannelHeader(msg)
	if err != nil {
		return nil, false, nil, fmt.Errorf("could not determine channel ID: %s", err)
	}

	cs := r.GetChain(chdr.ChannelId)
	// New channel creation
	if cs == nil {
		cs = r.systemChannel
	}

	isConfig := false
	switch cs.ClassifyMsg(chdr) {
	case msgprocessor.ConfigUpdateMsg:
		isConfig = true
	case msgprocessor.ConfigMsg:
		return chdr, false, nil, errors.New("message is of type that cannot be processed directly")
	default:
	}

	return chdr, isConfig, cs, nil
}
```

该方法按通道 ID 查找对应的 ChainSupport 结构作为处理器。如果通道不存在（如创建通道时），则使用系统通道的 ChainSupport。CONFIG_UPDATE 类型的消息按配置更新处理；CONFIG 和 ORDERER_TRANSACTION 类型的消息不能直接提交，返回错误。

之后，对普通消息和配置更新消息分别处理。下面以应用通道为例。

##### 处理普通消息

普通消息依次经过检查、等待共识模块就绪和提交排序三步。

```go
configSeq, err := processor.ProcessNormalMsg(msg)
err = processor.WaitReady()
err = processor.Order(msg, configSeq)
```

ProcessNormalMsg 由 [StandardChannel](../msgprocessor/standardchannel_go.md) 结构实现，依次执行各过滤器，其中签名过滤器要求消息的签名满足通道的 Writers 策略。检查通过后，返回当前的配置序列号。

Order 由通道使用的共识模块（solo、kafka 或 etcdraft）实现。以 kafka 为例，chainImpl 结构将消息和配置序列号封装为 KafkaMessage，通过 enqueue 方法发给 Kafka 集群。

```go
func (chain *chainImpl) order(env *cb.Envelope, configSeq uint64, originalOffset int64) error {
	marshaledEnv, err := utils.Marshal(env)
	if err != nil {
		return errors.Errorf("cannot enqueue, unable to marshal envelope: %s", err)
	}
	if !chain.enqueue(newNormalMessage(marshaledEnv, configSeq, originalOffset)) {
		return errors.Errorf("cannot enqueue")
	}
	return nil
}
```

##### 处理配置更新消息

处理配置更新消息时，先根据当前配置生成新的配置消息，再提交排序。

```go
config, configSeq, err := processor.ProcessConfigUpdateMsg(msg)
err = processor.WaitReady()
err = processor.Configure(config, configSeq)
```

ProcessConfigUpdateMsg 同样由 [StandardChannel](../msgprocessor/standardchannel_go.md) 结构实现，返回签名后的 CONFIG 消息和配置序列号。Configure 的过程与 Order 类似，只是将消息封装为配置类型的 KafkaMessage。

##### 返回响应

消息成功提交给共识模块后，返回 SUCCESS，此时消息尚未写入区块。处理失败时，返回以下状态和错误信息：

* BAD_REQUEST：消息无法解析或未通过检查。
* NOT_FOUND：通道不存在。
* FORBIDDEN：签名不满足策略。
* SERVICE_UNAVAILABLE：共识模块未就绪或提交失败，或通道处于共识迁移的维护状态。
