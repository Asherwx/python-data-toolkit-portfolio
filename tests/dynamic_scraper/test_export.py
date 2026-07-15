import csv
from io import StringIO

from data_toolkit.dynamic_scraper.export import records_to_csv
from data_toolkit.dynamic_scraper.models import DynamicRecord


def test_records_to_csv_emits_utf8_bom_and_rows() -> None:
    payload = records_to_csv(
        [DynamicRecord("样例", "10", "http://localhost/demo")]
    )
    rows = list(csv.DictReader(StringIO(payload.decode("utf-8-sig"))))
    assert rows == [
        {"title": "样例", "value": "10", "source_url": "http://localhost/demo"}
    ]
