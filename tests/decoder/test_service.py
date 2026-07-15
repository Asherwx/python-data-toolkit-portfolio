import pytest

from data_toolkit.decoder.service import flatten_json, format_json, transform_text
from data_toolkit.errors import DecodeError, ValidationError


@pytest.mark.parametrize(
    ("operation", "value", "expected"),
    [
        ("base64-decode", "5L2g5aW9", "你好"),
        ("base64-encode", "你好", "5L2g5aW9"),
        ("url-decode", "%E4%BD%A0%E5%A5%BD", "你好"),
        ("url-encode", "你好", "%E4%BD%A0%E5%A5%BD"),
        ("unicode-decode", r"\u4f60\u597d", "你好"),
    ],
)
def test_transform_text(operation: str, value: str, expected: str) -> None:
    assert transform_text(operation, value) == expected


def test_flatten_json_uses_dot_and_list_indices() -> None:
    assert flatten_json({"user": {"name": "Ada"}, "tags": ["a", "b"]}) == {
        "user.name": "Ada",
        "tags.0": "a",
        "tags.1": "b",
    }


def test_format_json_is_readable_and_preserves_chinese() -> None:
    assert format_json('{"message":"你好"}') == '{\n  "message": "你好"\n}'


def test_invalid_base64_has_safe_error() -> None:
    with pytest.raises(DecodeError, match="Base64"):
        transform_text("base64-decode", "%%")


def test_empty_input_is_rejected() -> None:
    with pytest.raises(ValidationError, match="empty"):
        transform_text("base64-encode", "")
