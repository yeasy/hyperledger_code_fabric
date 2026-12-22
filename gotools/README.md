# gotools

> 源码版本：Fabric v3.1.5

开发 Fabric 需要一些 Go 工具，由仓库根目录下的 `gotools.mk` 安装，版本大多记录在 `tools/go.mod` 中，`staticcheck` 的版本由 `gotools.mk` 指定。可以按名称安装单个工具：

```bash
make gotool.ginkgo
```

`make gotools` 用于安装全部工具。但 v3.1.5 的 `gotools.mk` 没有设置 `govulncheck` 的包路径，执行到该工具时会报错并停止，后面的工具也不会安装。应先把 `govulncheck` 安装到 `$(go env GOPATH)/bin`，再执行 `make gotools`。

| 工具 | 用途 |
|---|---|
| `protoc-gen-go`、`protoc-gen-go-grpc` | 根据 proto 文件生成 Go 代码 |
| `counterfeiter`、`mockery` | 生成测试用的模拟对象 |
| `ginkgo` | 运行集成测试 |
| `gofumpt`、`goimports` | 格式化代码 |
| `staticcheck`、`govulncheck` | 静态检查，查找已知漏洞 |
| `golint`、`misspell` | 检查代码风格和拼写 |
| `gocov`、`gocov-xml` | 统计测试覆盖率 |
| `gendoc`、`swagger` | 生成监控指标和 HTTP 接口的文档 |
