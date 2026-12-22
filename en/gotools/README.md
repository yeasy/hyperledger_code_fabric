# gotools

> Source version: Fabric v3.1.5

Fabric development needs several Go tools. `gotools.mk` in the root of the repository installs them, and `tools/go.mod` records their versions. Install all of them with:

```bash
make gotools
```

| Tool | Purpose |
|---|---|
| `protoc-gen-go`, `protoc-gen-go-grpc` | Generate Go code from proto files |
| `counterfeiter`, `mockery` | Generate mocks for tests |
| `ginkgo` | Runs the integration tests |
| `gofumpt`, `goimports` | Format code |
| `staticcheck`, `govulncheck` | Static analysis and known vulnerabilities |
| `gocov`, `gocov-xml` | Measure test coverage |
| `gendoc`, `swagger` | Generate documentation for metrics and HTTP interfaces |
