from io import BytesIO

from openpyxl import Workbook

from .models import StaticRecord


def records_to_xlsx(records: list[StaticRecord]) -> bytes:
    book = Workbook()
    sheet = book.active
    sheet.title = "records"
    sheet.append(("text", "author", "tags", "source_url"))
    for record in records:
        sheet.append(
            (record.text, record.author, ", ".join(record.tags), record.source_url)
        )
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    sheet.column_dimensions["A"].width = 48
    sheet.column_dimensions["B"].width = 18
    sheet.column_dimensions["C"].width = 24
    sheet.column_dimensions["D"].width = 44
    stream = BytesIO()
    book.save(stream)
    return stream.getvalue()

