# gotools

> 源码版本：Fabric v3.1.5

开发 Fabric 需要一些 Go 工具，由仓库根目录下的 `gotools.mk` 安装，版本记录在 `tools/go.mod` 中。执行以下命令安装全部工具：

```bash
make gotools
```

| 工具 | 用途 |
|---|---|
| `protoc-gen-go`、`protoc-gen-go-grpc` | 根据 proto 文件生成 Go 代码 |
| `counterfeiter`、`mockery` | 生成测试用的模拟对象 |
| `ginkgo` | 运行集成测试 |
| `gofumpt`、`goimports` | 格式化代码 |
| `staticcheck`、`govulncheck` | 静态检查，查找已知漏洞 |
| `gocov`、`gocov-xml` | 统计测试覆盖率 |
| `gendoc`、`swagger` | 生成监控指标和 HTTP 接口的文档 |
