import pytest

from data_toolkit.decoder.protobuf import decode_message
from data_toolkit.errors import DecodeError


SCHEMA = 'syntax = "proto3"; message Person { string name = 1; int32 age = 2; }'


def test_decode_message_uses_supplied_schema() -> None:
    assert decode_message(bytes.fromhex("0a034164611025"), SCHEMA, "Person") == {
        "name": "Ada",
        "age": 37,
    }


def test_decode_message_rejects_unknown_type() -> None:
    with pytest.raises(DecodeError, match="message type"):
        decode_message(b"", SCHEMA, "Missing")


def test_decode_message_rejects_unsupported_schema_field() -> None:
    with pytest.raises(DecodeError, match="Unsupported"):
        decode_message(b"", "message Item { double score = 1; }", "Item")

