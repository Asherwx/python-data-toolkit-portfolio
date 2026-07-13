from pathlib import Path

import pytest

from data_toolkit.dynamic_scraper.service import collect_dynamic_items
from data_toolkit.errors import ValidationError


@pytest.mark.asyncio
async def test_collect_dynamic_items_reads_rendered_content(
    local_fixture_server: str, tmp_path: Path
) -> None:
    result = await collect_dynamic_items(
        url=f"{local_fixture_server}/dynamic.html",
        allowed_hosts=("127.0.0.1",),
        max_clicks=1,
        debug_dir=tmp_path,
    )
    assert [(item.title, item.value) for item in result] == [
        ("Sample A", "10"),
        ("Sample B", "20"),
        ("Sample C", "30"),
    ]


@pytest.mark.asyncio
async def test_collect_dynamic_items_rejects_non_allowlisted_url(tmp_path: Path) -> None:
    with pytest.raises(ValidationError, match="allowed"):
        await collect_dynamic_items(
            "https://example.com", ("127.0.0.1",), 0, tmp_path
        )

