import os
from pathlib import Path
from urllib.parse import urlparse

from playwright.async_api import TimeoutError as PlaywrightTimeoutError
from playwright.async_api import async_playwright

from data_toolkit.errors import ExtractionError, ValidationError

from .models import DynamicRecord


async def collect_dynamic_items(
    url: str,
    allowed_hosts: tuple[str, ...],
    max_clicks: int,
    debug_dir: Path,
) -> list[DynamicRecord]:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or parsed.hostname not in allowed_hosts:
        raise ValidationError("Target URL is not allowed")
    if not 0 <= max_clicks <= 10:
        raise ValidationError("max_clicks must be between 0 and 10")

    debug_dir.mkdir(parents=True, exist_ok=True)
    records: list[DynamicRecord] = []
    async with async_playwright() as playwright:
        channel = os.getenv("DATA_TOOLKIT_BROWSER_CHANNEL") or None
        browser = await playwright.chromium.launch(headless=True, channel=channel)
        page = await browser.new_page()
        try:
            await page.goto(url, wait_until="networkidle", timeout=15_000)
            await page.wait_for_selector(".item", timeout=5_000)
            for _ in range(max_clicks):
                button = page.locator("#load-more")
                if not await button.is_visible():
                    break
                await button.click()

            for node in await page.locator(".item").all():
                title = (await node.locator(".title").inner_text()).strip()
                value = (await node.locator(".value").inner_text()).strip()
                if title:
                    records.append(DynamicRecord(title, value, url))
        except PlaywrightTimeoutError as exc:
            await page.screenshot(path=debug_dir / "debug-timeout.png")
            raise ExtractionError("Dynamic page timed out") from exc
        finally:
            await browser.close()

    if not records:
        raise ExtractionError("No rendered items were found")
    return records
