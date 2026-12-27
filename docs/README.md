# docs

> 源码版本：Fabric v3.1.5

[Fabric 官方文档](https://hyperledger-fabric.readthedocs.io/)的源文件存放在 `docs/source` 目录中。网站首页默认显示 v2.5 的文档，v3.x 的文档见 [latest 版本](https://hyperledger-fabric.readthedocs.io/en/latest/)。

阅读源码时，以下内容较有帮助：

* `whatsnew.rst` 和仓库根目录下的 `release_notes`：各版本的变化；
* `upgrade_to_newest_version.md`：升级步骤和不兼容的改动；
* `commands` 目录：命令行参考，大多由 `scripts/help_docs.sh` 根据程序的帮助信息生成；
* `metrics_reference.rst`：监控指标，根据源码生成。

在仓库根目录执行 `make docs`，可以在本地生成 HTML 文档，需要 Docker。
