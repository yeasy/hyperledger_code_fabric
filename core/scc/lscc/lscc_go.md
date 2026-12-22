#### lscc.go

> 源码版本：Fabric 1.4 及更早版本

LSCC（Lifecycle System Chaincode）负责管理链码的整个生命周期。

`Invoke()` 方法根据第一个参数执行不同的操作。除 install、deploy 和 upgrade 外，每个操作都有一个作用相同的别名。

| 操作 | 参数（不包括操作名称） |
| -- | -- |
| install | 1.ChaincodeDeploymentSpec 或签名的安装包 |
| deploy <br> upgrade | 1.通道 ID <br> 2.ChaincodeDeploymentSpec <br> 3.背书策略（可选） <br> 4.escc（可选） <br> 5.vscc（可选） <br> 6.私有数据集合配置（可选，通道需要启用 PrivateChannelData 能力） |
| getid（ChaincodeExists） <br> getdepspec（GetDeploymentSpec） <br> getccdata（GetChaincodeData） | 1.通道 ID <br> 2.链码名称 |
| getchaincodes（GetChaincodes） <br> getinstalledchaincodes（GetInstalledChaincodes） | 无 |
| GetCollectionsConfig（getcollectionsconfig） | 1.链码名称 |

#### install

* 检查签名提案是否满足本地 MSP 的 Admins 策略，即请求者是否为 Peer 所属组织的管理员。
* 调用 `executeInstall()`：
  * 检查链码名称和版本是否合法，并且名称不是系统链码的名称。
  * 从安装包中提取 CouchDB 索引定义，应用到已实例化该链码的通道。
  * 将安装包写入 Peer 的文件系统。

#### deploy

实例化链码。lscc 是系统链码，endorser 不对这类提案检查通道的 Writers 策略（见 [endorser.go](../../endorser/endorser_go.md)），背书时的权限由下面的实例化策略控制。

* 对省略的参数使用默认值：背书策略为通道中任意一个组织的成员签名，escc 和 vscc 分别为 `escc` 和 `vscc`。这两个参数是背书插件和验证插件的名称，对应 core.yaml 中 `peer.handlers` 的 endorsers 和 validators 配置。
* 检查链码名称和版本是否合法，并从 Peer 的文件系统读取该链码的安装包。因此，执行背书的 Peer 必须已经安装该链码。
* 调用 `executeDeploy()`：
  * 检查链码在通道中还没有实例化。
  * 检查提案签名者是否满足实例化策略。签名的安装包使用包中指定的策略，其他安装包默认允许通道中任意一个组织的管理员实例化。
  * 将 ChaincodeData 写入 lscc 的状态，键为链码名称，另外写入私有数据集合配置。

lscc 只记录链码定义。启动链码和执行 `Init()` 由 endorser 完成。

#### upgrade

过程与 deploy 类似，不同之处如下：

* 链码必须已经实例化，并且新版本号与当前版本号不同。
* 提案签名者需要同时满足当前版本和新版本的实例化策略。
* 只有通道启用 CollectionUpgrade 能力时，才能更新私有数据集合配置。
* 设置一个名为 upgrade 的链码事件。

#### getid、getdepspec 和 getccdata

默认要求请求者满足通道的 Readers 策略，并且链码已经实例化。

* getid 返回链码名称。
* getdepspec 返回序列化后的 ChaincodeDeploymentSpec。
* getccdata 返回序列化后的 ChaincodeData。

#### getchaincodes 和 getinstalledchaincodes

* getchaincodes 返回通道中所有已实例化的链码，默认要求请求者满足通道的 Readers 策略。
* getinstalledchaincodes 返回 Peer 上所有已安装的链码，要求请求者满足本地 MSP 的 Admins 策略。

#### GetCollectionsConfig

返回链码的私有数据集合配置，默认要求请求者满足通道的 Readers 策略。
