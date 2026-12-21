# protos

> Source version: Fabric 1.4 and earlier, update pending

The protos package contains all Protocol Buffers data structures and message protocols.

It defines all the basic data structures (message) and declares the gRPC service interfaces (service).

The `.proto` files contain Protocol Buffers declarations. The `.pb.go` files contain Go code generated from the `.proto` files.

Download the Protocol Buffers tools [here](https://developers.google.com/protocol-buffers/docs/downloads). The 3.0 release series is recommended.

After downloading and installing the tools, install the compiler plugin for the target language. For example, to generate Go code, install `protoc-gen-go`.

```sh
$ go get github.com/golang/protobuf/protoc-gen-go
```

The Protocol Buffers compiler can generate source files in several languages from Protocol Buffers definition files.

```sh
$ protoc \
--proto_path=IMPORT_PATH \
--cpp_out=DST_DIR \
--java_out=DST_DIR \
--python_out=DST_DIR \
--go_out=DST_DIR \
--ruby_out=DST_DIR \
--javanano_out=DST_DIR \
--objc_out=DST_DIR \
--csharp_out=DST_DIR \
path/to/file.proto
```

The `--proto_path=IMPORT_PATH` option specifies where to look for files imported by a proto file. It is equivalent to `-I=IMPORT_PATH`. Repeat the option to specify multiple import paths.

To generate code with gRPC support, add the `plugins=grpc` option, as in the following example.

```sh
$ protoc \
--proto_path=IMPORT_PATH \
--go_out=plugins=grpc:DST_DIR \
path/to/file.proto
```

By default, generated structs generally provide at least four methods.

* Reset() resets the struct.
* String() string returns a string representation of the object.
* ProtoMessage() identifies the struct as a protocol message.
* Descriptor([]byte, []int) provides descriptor information.
