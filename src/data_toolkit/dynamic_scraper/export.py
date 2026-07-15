import csv
from io import StringIO

from .models import DynamicRecord


def records_to_csv(records: list[DynamicRecord]) -> bytes:
    stream = StringIO(newline="")
    writer = csv.DictWriter(
        stream,
        fieldnames=("title", "value", "source_url"),
    )
    writer.writeheader()
    for record in records:
        writer.writerow(
            {
                "title": record.title,
                "value": record.value,
                "source_url": record.source_url,
            }
        )
    return stream.getvalue().encode("utf-8-sig")

