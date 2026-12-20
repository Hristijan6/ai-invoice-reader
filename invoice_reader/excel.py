"""Excel output: sheet 1 = valid invoices, sheet 2 = invoices that need review."""

from datetime import datetime

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

from .i18n import t
from .validator import FIELDS, duplicate_key

EXTRA_OK = ("file", "processed")
EXTRA_REVIEW = ("file", "processed", "reason")
WIDTHS = {"supplier_name": 28, "invoice_number": 16, "file": 18, "reason": 45}


def _style_header(ws, color: str) -> None:
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=color)
        cell.alignment = Alignment(vertical="center")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def open_workbook(path):
    """Open the workbook, or create it with headers in the current language."""
    if path.exists():
        return load_workbook(path)
    wb = Workbook()
    ok = wb.active
    ok.title = t("sheet_ok")
    review = wb.create_sheet(t("sheet_review"))
    for ws, extra, color in ((ok, EXTRA_OK, "3B2DB5"), (review, EXTRA_REVIEW, "C2410C")):
        columns = list(FIELDS) + list(extra)
        ws.append([t(f"col_{c}") for c in columns])
        for i, c in enumerate(columns, start=1):
            ws.column_dimensions[ws.cell(1, i).column_letter].width = WIDTHS.get(c, 15)
        _style_header(ws, color)
    return wb


def existing_keys(wb) -> set:
    keys = set()
    for row in wb.worksheets[0].iter_rows(min_row=2, values_only=True):
        key = duplicate_key(dict(zip(FIELDS, row)))
        if key:
            keys.add(key)
    return keys


def write_row(wb, data: dict, filename: str, reason: str = "") -> None:
    values = [data.get(f) for f in FIELDS] + [filename, datetime.now().strftime("%Y-%m-%d %H:%M")]
    ws = wb.worksheets[1] if reason else wb.worksheets[0]
    ws.append(values + ([reason] if reason else []))
    for col in (6, 7, 8):  # amounts
        ws.cell(ws.max_row, col).number_format = "#,##0.00"
    ws.auto_filter.ref = ws.dimensions
