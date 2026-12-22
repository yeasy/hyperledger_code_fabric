# scripts

> 源码版本：Fabric v3.1.5

`scripts` 目录中的脚本大多由 `Makefile` 调用。

| 脚本 | 用途 |
|---|---|
| `scripts/install-fabric.sh` | 下载发布的程序、镜像和示例，可以单独使用 |
| `scripts/run-unit-tests.sh` | 运行单元测试，对应 `make unit-test` |
| `scripts/run-integration-tests.sh` | 运行集成测试，对应 `make integration-test` |
| `scripts/golinter.sh` | 检查代码格式，运行静态检查，对应 `make linter` |
| `scripts/compile_protos.sh` | 根据 proto 文件生成代码，对应 `make protos` |
| `help_docs.sh`、`metrics_doc.sh`、`swagger.sh` | 生成或检查文档 |
| `check_*.sh` | 检查许可证、拼写和多余的空格等 |

`make native` 编译全部程序，结果位于 `build/bin`。修改代码后，先执行 `make basic-checks`，再运行相关包的测试。

1.4 及更早版本的说明见 [附录](../legacy/README.md)。
