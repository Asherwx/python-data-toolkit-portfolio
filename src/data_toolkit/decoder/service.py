import base64
import binascii
import json
from typing import Any
from urllib.parse import quote, unquote

from data_toolkit.errors import DecodeError, ValidationError


def transform_text(operation: str, value: str) -> str:
    if not value:
        raise ValidationError("Input cannot be empty")
    try:
        if operation == "base64-encode":
            return base64.b64encode(value.encode("utf-8")).decode("ascii")
        if operation == "base64-decode":
            return base64.b64decode(value, validate=True).decode("utf-8")
        if operation == "url-encode":
            return quote(value, safe="")
        if operation == "url-decode":
            return unquote(value)
        if operation == "unicode-decode":
            return value.encode("ascii").decode("unicode_escape")
    except (binascii.Error, UnicodeError) as exc:
        label = "Base64" if operation.startswith("base64") else operation
        raise DecodeError(f"Invalid {label} input") from exc
    raise ValidationError("Unsupported operation")


def format_json(value: str) -> str:
    if not value:
        raise ValidationError("Input cannot be empty")
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as exc:
        raise DecodeError(f"Invalid JSON at line {exc.lineno}, column {exc.colno}") from exc
    return json.dumps(parsed, ensure_ascii=False, indent=2)


def flatten_json(value: Any, prefix: str = "") -> dict[str, Any]:
    output: dict[str, Any] = {}
    if isinstance(value, dict):
        for key, child in value.items():
            child_prefix = f"{prefix}.{key}" if prefix else str(key)
            output.update(flatten_json(child, child_prefix))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            child_prefix = f"{prefix}.{index}" if prefix else str(index)
            output.update(flatten_json(child, child_prefix))
    else:
        output[prefix] = value
    return output


def flatten_json_text(value: str) -> str:
    if not value:
        raise ValidationError("Input cannot be empty")
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as exc:
        raise DecodeError(f"Invalid JSON at line {exc.lineno}, column {exc.colno}") from exc
    return json.dumps(flatten_json(parsed), ensure_ascii=False, indent=2)

