# scripts

> Source version: Fabric v3.1.5

Most scripts in the `scripts` directory are called by the `Makefile`.

| Script | Purpose |
|---|---|
| `scripts/install-fabric.sh` | Downloads released programs, images and samples. It can be used on its own |
| `scripts/run-unit-tests.sh` | Runs the unit tests, for `make unit-test` |
| `scripts/run-integration-tests.sh` | Runs the integration tests, for `make integration-test` |
| `scripts/golinter.sh` | Checks formatting and runs static analysis, for `make linter` |
| `scripts/compile_protos.sh` | Generates code from proto files, for `make protos` |
| `help_docs.sh`, `metrics_doc.sh`, `swagger.sh` | Generate or check documentation |
| `check_*.sh` | Check licenses, spelling, trailing spaces and so on |

`make native` compiles all programs into `build/bin`. After changing code, run `make basic-checks` first and then the tests of the related packages.

For Fabric 1.4 and earlier, see the [appendix](../legacy/README.md).
