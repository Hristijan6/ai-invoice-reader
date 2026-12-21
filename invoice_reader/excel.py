"""Excel output: sheet 1 = valid invoices, sheet 2 = invoices that need review."""

import json
import shutil
from datetime import datetime
from pathlib import Path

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


# ---------------------------------------------------------------- duplicate memory
# Keys of valid invoices are also kept in seen.json, so duplicate detection keeps
# working after the Excel file is archived and a new one is started.

def load_seen(path: Path) -> set:
    try:
        return {tuple(k) for k in json.loads(path.read_text(encoding="utf-8"))}
    except (OSError, ValueError, TypeError):
        return set()


def save_seen(path: Path, keys: set) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(sorted(list(k) for k in keys), ensure_ascii=False), encoding="utf-8")


def archive_workbook(path: Path, archive_dir: Path, seen_path: Path):
    """Move the Excel file to archive_dir with a timestamp; the next run starts a new one.

    Its duplicate keys are saved to seen_path first. Returns the archived path, or None
    if there was no Excel file. Raises PermissionError if the file is open in Excel.
    """
    if not path.exists():
        return None
    save_seen(seen_path, load_seen(seen_path) | existing_keys(load_workbook(path)))
    archive_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    dest = archive_dir / f"{path.stem}_{stamp}{path.suffix}"
    n = 2
    while dest.exists():
        dest = archive_dir / f"{path.stem}_{stamp}_{n}{path.suffix}"
        n += 1
    shutil.move(str(path), dest)
    return dest
