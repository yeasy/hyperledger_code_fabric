### txutils.go

> 源码版本：Fabric 1.4 及更早版本

#### CreateSignedTx(proposal, signer, resps)

根据提案和背书响应生成签名的交易。参数 resps 为可变参数，接收一个或多个 `ProposalResponse`。

首先进行检查，不满足以下任一条件时返回错误：

* 至少有一个背书响应，且第一个响应的状态码在 200 到 399 之间；
* 签名者与提案头部中的创建者一致；
* 所有 `ProposalResponse.Payload` 逐字节相同，即各背书节点的模拟结果一致。

检查通过后，按照下图的结构封装交易并签名。

图中灰字注明各部分取自提案还是背书响应。

![CreateSignedTx() 生成的 Envelope 结构及各部分的来源](../_images/structure_of_Envelope.svg)
