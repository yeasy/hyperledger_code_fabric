# gotools

> Source version: Fabric v3.1.5

Fabric development needs several Go tools. `gotools.mk` in the root of the repository installs them, and `tools/go.mod` records most of their versions. The version of `staticcheck` is set in `gotools.mk`. Install a single tool by name:

```bash
make gotool.ginkgo
```

`make gotools` installs all of them. However, `gotools.mk` in v3.1.5 has no package path for `govulncheck`, so the command stops there and does not install the remaining tools. Install `govulncheck` into `$(go env GOPATH)/bin` first, then run `make gotools`.

| Tool | Purpose |
|---|---|
| `protoc-gen-go`, `protoc-gen-go-grpc` | Generate Go code from proto files |
| `counterfeiter`, `mockery` | Generate mocks for tests |
| `ginkgo` | Runs the integration tests |
| `gofumpt`, `goimports` | Format code |
| `staticcheck`, `govulncheck` | Static analysis and known vulnerabilities |
| `golint`, `misspell` | Check style and spelling |
| `gocov`, `gocov-xml` | Measure test coverage |
| `gendoc`, `swagger` | Generate documentation for metrics and HTTP interfaces |
