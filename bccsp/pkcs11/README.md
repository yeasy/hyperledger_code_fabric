## pkcs11

> 源码版本：Fabric 1.4 及更早版本

基于 PKCS #11 标准实现 BCCSP 接口：ECDSA 密钥的生成、签名和验签由硬件安全模块（HSM）完成，其他操作由内置的软件 BCCSP 完成。`softwareverify` 设为 true 时，验签也改由软件完成。
