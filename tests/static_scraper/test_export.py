from io import BytesIO

from openpyxl import load_workbook

from data_toolkit.static_scraper.export import records_to_xlsx
from data_toolkit.static_scraper.models import StaticRecord


def test_records_to_xlsx_contains_headers_and_values() -> None:
    payload = records_to_xlsx([
        StaticRecord("Alpha", "Ada", ("python", "data"), "https://example.test/1")
    ])
    sheet = load_workbook(BytesIO(payload)).active
    assert list(sheet.values) == [
        ("text", "author", "tags", "source_url"),
        ("Alpha", "Ada", "python, data", "https://example.test/1"),
    ]

