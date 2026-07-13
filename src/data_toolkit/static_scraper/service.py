from urllib.parse import urlparse

import httpx

from data_toolkit.errors import ExtractionError, ValidationError

from .models import StaticRecord
from .parser import parse_quotes


async def collect_quotes(
    base_url: str,
    pages: int,
    client: httpx.AsyncClient,
    allowed_hosts: tuple[str, ...],
) -> list[StaticRecord]:
    parsed = urlparse(base_url)
    if parsed.scheme not in {"http", "https"} or parsed.hostname not in allowed_hosts:
        raise ValidationError("Target URL is not allowed")
    if not 1 <= pages <= 100:
        raise ValidationError("pages must be between 1 and 100")

    unique: dict[tuple[str, str], StaticRecord] = {}
    for page in range(1, pages + 1):
        try:
            response = await client.get(
                base_url,
                params={"page": page},
                timeout=15.0,
                follow_redirects=False,
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise ExtractionError(f"Page {page} request failed") from exc
        for record in parse_quotes(response.text, str(response.url)):
            unique.setdefault((record.text, record.author), record)

    if not unique:
        raise ExtractionError("No records matched the expected page structure")
    return list(unique.values())
