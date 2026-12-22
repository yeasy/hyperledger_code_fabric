### proputils.go

> 源码版本：Fabric 1.4 及更早版本

#### CreateChaincodeProposal

根据 ChaincodeInvocationSpec 构造交易提案：

1. 生成随机数，与调用者的序列化身份拼接后计算 SHA-256 哈希，得到交易 ID。
2. 构建 ChaincodeHeaderExtension（含有 ChaincodeID）。
3. 构建 ChaincodeProposalPayload（含有 ChaincodeInvocationSpec）。
4. 获取时间戳。
5. 构建 Header。
6. 返回 Proposal 和交易 ID。
