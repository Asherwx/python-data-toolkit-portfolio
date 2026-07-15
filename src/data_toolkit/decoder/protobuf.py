import re

from google.protobuf import descriptor_pb2, descriptor_pool, json_format, message_factory
from google.protobuf.message import DecodeError as ProtobufDecodeError

from data_toolkit.errors import DecodeError, ValidationError


_FIELD_TYPES = {
    "string": descriptor_pb2.FieldDescriptorProto.TYPE_STRING,
    "bytes": descriptor_pb2.FieldDescriptorProto.TYPE_BYTES,
    "bool": descriptor_pb2.FieldDescriptorProto.TYPE_BOOL,
    "int32": descriptor_pb2.FieldDescriptorProto.TYPE_INT32,
    "int64": descriptor_pb2.FieldDescriptorProto.TYPE_INT64,
    "uint32": descriptor_pb2.FieldDescriptorProto.TYPE_UINT32,
    "uint64": descriptor_pb2.FieldDescriptorProto.TYPE_UINT64,
}
_MESSAGE_PATTERN = re.compile(r"\bmessage\s+(\w+)\s*\{([^}]*)\}", re.DOTALL)
_FIELD_PATTERN = re.compile(
    r"\b(string|bytes|bool|int32|int64|uint32|uint64)\s+(\w+)\s*=\s*(\d+)\s*;"
)


def _build_file_descriptor(schema: str) -> descriptor_pb2.FileDescriptorProto:
    cleaned = re.sub(r"//.*?$|/\*.*?\*/", "", schema, flags=re.MULTILINE | re.DOTALL)
    message_matches = list(_MESSAGE_PATTERN.finditer(cleaned))
    if not message_matches:
        raise DecodeError("No supported message definition was found")

    file_descriptor = descriptor_pb2.FileDescriptorProto(
        name="portfolio_input.proto",
        syntax="proto3",
    )
    for message_match in message_matches:
        name, body = message_match.groups()
        message = file_descriptor.message_type.add(name=name)
        field_matches = list(_FIELD_PATTERN.finditer(body))
        unparsed = _FIELD_PATTERN.sub("", body).strip()
        if unparsed or not field_matches:
            raise DecodeError("Unsupported Protobuf schema field")
        for field_match in field_matches:
            field_type, field_name, number = field_match.groups()
            field = message.field.add(
                name=field_name,
                number=int(number),
                label=descriptor_pb2.FieldDescriptorProto.LABEL_OPTIONAL,
                type=_FIELD_TYPES[field_type],
            )
            if field.number < 1:
                raise DecodeError("Protobuf field numbers must be positive")
    return file_descriptor


def decode_message(payload: bytes, schema: str, message_type: str) -> dict[str, object]:
    if len(payload) > 1_000_000:
        raise ValidationError("Protobuf payload exceeds 1 MB")
    if len(schema.encode("utf-8")) > 100_000:
        raise ValidationError("Protobuf schema exceeds 100 KB")
    file_descriptor = _build_file_descriptor(schema)
    pool = descriptor_pool.DescriptorPool()
    try:
        pool.Add(file_descriptor)
        descriptor = pool.FindMessageTypeByName(message_type)
    except KeyError as exc:
        raise DecodeError(f"Unknown Protobuf message type: {message_type}") from exc
    except Exception as exc:
        raise DecodeError("Invalid Protobuf schema") from exc

    message_class = message_factory.GetMessageClass(descriptor)
    message = message_class()
    try:
        message.ParseFromString(payload)
    except ProtobufDecodeError as exc:
        raise DecodeError("Payload does not match the Protobuf schema") from exc
    return json_format.MessageToDict(
        message,
        preserving_proto_field_name=True,
    )
