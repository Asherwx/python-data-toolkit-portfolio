from pathlib import Path

from typer.testing import CliRunner

from data_toolkit.cli import app


runner = CliRunner()


def test_decoder_command_prints_result() -> None:
    result = runner.invoke(app, ["decode", "base64-decode", "5L2g5aW9"])
    assert result.exit_code == 0
    assert "你好" in result.output


def test_json_format_command_preserves_chinese() -> None:
    result = runner.invoke(app, ["json-format", '{"message":"你好"}'])
    assert result.exit_code == 0
    assert '"message": "你好"' in result.output


def test_static_command_rejects_excessive_pages() -> None:
    result = runner.invoke(app, ["static", "--pages", "101"])
    assert result.exit_code != 0
    assert "100" in result.output


def test_protobuf_command_decodes_sample(tmp_path: Path) -> None:
    schema = tmp_path / "person.proto"
    payload = tmp_path / "person.bin"
    schema.write_text(
        'syntax = "proto3"; message Person { string name = 1; int32 age = 2; }',
        encoding="utf-8",
    )
    payload.write_bytes(bytes.fromhex("0a034164611025"))
    result = runner.invoke(
        app,
        ["protobuf", str(payload), str(schema), "Person"],
    )
    assert result.exit_code == 0
    assert '"name": "Ada"' in result.output
