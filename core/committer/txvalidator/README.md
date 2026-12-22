### txvalidator

> 源码版本：Fabric 1.4 及更早版本

在提交区块前验证其中的交易。

TxValidator 的 `Validate()` 方法并发验证各交易，包括检查格式和签名、交易 ID 是否重复，并调用验证插件检查背书策略。同时验证的交易数不超过 `peer.validatorPoolSize`，默认为 CPU 核数。

验证结果写入区块元数据的 TRANSACTIONS\_FILTER 字段。无效的交易仍保留在区块中，但不会更新状态数据库。
