# Schemas

Vendored from the original message schemas snapshot 0a20f8c. The schema sources and
generated bindings are available under the [MIT License](LICENSE).

Generated Python modules are committed and installed with the project.
No external schema repository or compiler is needed at runtime.
The protobuf wire package remains autonome. Local imports use schemas.

To regenerate with Python 3.10 or newer from the repository root

    python -m pip install grpcio-tools==1.71.0
    python -m grpc_tools.protoc -I. --python_out=. schemas/*.proto

Both standalone projects vendor identical messages under the same namespace.
