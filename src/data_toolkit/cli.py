import asyncio
import json
from pathlib import Path

import httpx
import typer

from data_toolkit.config import Settings
from data_toolkit.decoder.protobuf import decode_message
from data_toolkit.decoder.service import flatten_json_text, format_json, transform_text
from data_toolkit.dynamic_scraper.export import records_to_csv
from data_toolkit.dynamic_scraper.service import collect_dynamic_items
from data_toolkit.errors import ToolkitError
from data_toolkit.static_scraper.export import records_to_xlsx
from data_toolkit.static_scraper.service import collect_quotes


app = typer.Typer(
    no_args_is_help=True,
    help="Safe web extraction and data decoding portfolio.",
)


def _fail(exc: ToolkitError) -> None:
    typer.echo(f"Error: {exc}", err=True)
    raise typer.Exit(code=2)


@app.command("decode")
def decode_command(operation: str, value: str) -> None:
    """Encode or decode Base64, URL, and Unicode text."""
    try:
        typer.echo(transform_text(operation, value))
    except ToolkitError as exc:
        _fail(exc)


@app.command("json-format")
def json_format_command(value: str) -> None:
    """Pretty-print JSON while preserving Unicode text."""
    try:
        typer.echo(format_json(value))
    except ToolkitError as exc:
        _fail(exc)


@app.command("json-flatten")
def json_flatten_command(value: str) -> None:
    """Flatten nested JSON using dot paths."""
    try:
        typer.echo(flatten_json_text(value))
    except ToolkitError as exc:
        _fail(exc)


@app.command("protobuf")
def protobuf_command(payload: Path, schema: Path, message_type: str) -> None:
    """Decode a Protobuf payload using a supported proto3 schema subset."""
    try:
        result = decode_message(
            payload.read_bytes(),
            schema.read_text(encoding="utf-8"),
            message_type,
        )
        typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, UnicodeError) as exc:
        typer.echo(f"Error: unable to read input file: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    except ToolkitError as exc:
        _fail(exc)


@app.command("static")
def static_command(
    url: str = typer.Option("https://quotes.toscrape.com/", help="Allowlisted practice URL."),
    pages: int = typer.Option(1, min=1, max=100),
    output: Path = typer.Option(Path("output/static-records.xlsx")),
) -> None:
    """Collect an allowlisted static practice page into Excel."""

    async def run() -> bytes:
        settings = Settings()
        async with httpx.AsyncClient() as client:
            records = await collect_quotes(
                url,
                pages,
                client,
                settings.allowed_hosts,
            )
        return records_to_xlsx(records)

    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(asyncio.run(run()))
        typer.echo(f"Saved: {output}")
    except ToolkitError as exc:
        _fail(exc)


@app.command("dynamic")
def dynamic_command(
    url: str = typer.Option(..., help="Allowlisted local or authorized URL."),
    clicks: int = typer.Option(1, min=0, max=10),
    output: Path = typer.Option(Path("output/dynamic-records.csv")),
) -> None:
    """Collect a JavaScript-rendered page into UTF-8 CSV."""

    async def run() -> bytes:
        settings = Settings()
        records = await collect_dynamic_items(
            url,
            settings.allowed_hosts,
            clicks,
            settings.output_dir,
        )
        return records_to_csv(records)

    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(asyncio.run(run()))
        typer.echo(f"Saved: {output}")
    except ToolkitError as exc:
        _fail(exc)


if __name__ == "__main__":
    app()
