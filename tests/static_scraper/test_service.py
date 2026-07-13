import asyncio

import httpx
import pytest

from data_toolkit.errors import ExtractionError, ValidationError
from data_toolkit.static_scraper.service import collect_quotes


def test_collect_quotes_follows_bounded_pages_and_deduplicates() -> None:
    async def run() -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            page = request.url.params["page"]
            body = f'<div class="quote"><span class="text">Q{page}</span><small class="author">A</small></div>'
            return httpx.Response(200, text=body)

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            records = await collect_quotes(
                "https://quotes.toscrape.com/",
                pages=2,
                client=client,
                allowed_hosts=("quotes.toscrape.com",),
            )
        assert [record.text for record in records] == ["Q1", "Q2"]

    asyncio.run(run())


def test_collect_quotes_rejects_non_allowlisted_host() -> None:
    async def run() -> None:
        async with httpx.AsyncClient() as client:
            with pytest.raises(ValidationError, match="allowed"):
                await collect_quotes(
                    "http://127.0.0.1/admin", 1, client, ("quotes.toscrape.com",)
                )

    asyncio.run(run())


def test_collect_quotes_rejects_empty_result() -> None:
    async def run() -> None:
        transport = httpx.MockTransport(
            lambda request: httpx.Response(200, text="<html></html>")
        )
        async with httpx.AsyncClient(transport=transport) as client:
            with pytest.raises(ExtractionError, match="No records"):
                await collect_quotes(
                    "https://quotes.toscrape.com/",
                    1,
                    client,
                    ("quotes.toscrape.com",),
                )

    asyncio.run(run())

