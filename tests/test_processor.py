"""End-to-end test of the pipeline with a fake AI (no API key or network needed)."""

import pytest
from openpyxl import load_workbook

from invoice_reader import config, processor
from invoice_reader.i18n import set_language


@pytest.fixture
def data_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    monkeypatch.setattr(config, "INPUT_DIR", tmp_path / "input")
    monkeypatch.setattr(config, "DONE_DIR", tmp_path / "processed")
    monkeypatch.setattr(config, "REVIEW_DIR", tmp_path / "needs_review")
    monkeypatch.setattr(config, "EXCEL_PATH", tmp_path / "invoices.xlsx")
    monkeypatch.setattr(config, "LOG_PATH", tmp_path / "log.txt")
    monkeypatch.setattr(config, "SEEN_PATH", tmp_path / "seen.json")
    monkeypatch.setattr(config, "ARCHIVE_DIR", tmp_path / "archive")
    set_language("en")
    config.ensure_dirs()
    for name in ("a.pdf", "b.pdf", "c.jpg", "d.pdf", "e.pdf", "notes.txt"):
        (config.INPUT_DIR / name).write_bytes(b"fake")
    return tmp_path


FAKE = {
    "a": {"invoice_number": "1", "total_amount": 1180.0},
    "b": {"invoice_number": "2", "total_amount": 9999.0},  # wrong total
    "c": {"invoice_number": "1", "total_amount": 1180.0},  # duplicate of a
    "d": None,                                           # AI/network failure
    "e": {"invoice_number": "3", "invoice_date": None},  # missing date
}


def fake_extract(path, client, provider, model, on_retry=None):
    changes = FAKE[path.stem]
    if changes is None:
        raise RuntimeError("503 UNAVAILABLE")
    data = {"supplier_name": "Test DOO", "supplier_tax_id": "4030990123456", "invoice_date": "2026-11-01",
            "currency": "MKD", "net_amount": 1000.0, "vat_amount": 180.0, "total_amount": 1180.0}
    data.update(changes)
    return data


def run():
    lines = []
    result = processor.run({"provider": "gemini", "delay": 0}, log=lambda line, kind: lines.append(kind),
                           client=object(), extract_fn=fake_extract)
    return result, lines


def test_pipeline_sorts_files_and_writes_excel(data_dir):
    result, kinds = run()

    assert result == {"ok": 1, "review": 3, "failed": 1, "total": 5, "stopped": False}
    assert sorted(p.name for p in config.DONE_DIR.iterdir()) == ["a.pdf"]
    assert sorted(p.name for p in config.REVIEW_DIR.iterdir()) == ["b.pdf", "c.jpg", "e.pdf"]
    # the failed invoice stays for another try, unsupported files are ignored
    assert sorted(p.name for p in config.INPUT_DIR.iterdir()) == ["d.pdf", "notes.txt"]

    wb = load_workbook(config.EXCEL_PATH)
    ok_sheet, review_sheet = wb.worksheets
    assert ok_sheet.max_row == 2 and review_sheet.max_row == 4
    reasons = [row[-1] for row in review_sheet.iter_rows(min_row=2, values_only=True)]
    assert any("Totals don't match" in r for r in reasons)
    assert any("Duplicate" in r for r in reasons)
    assert any("Missing: Date" in r for r in reasons)
    assert kinds.count("error") == 1


def test_second_run_still_detects_duplicates_from_excel(data_dir):
    run()
    (config.INPUT_DIR / "a.pdf").write_bytes(b"fake")  # same invoice again
    result, _ = run()
    assert result["review"] == 1 and result["ok"] == 0


def test_stop_event_ends_run_early(data_dir):
    import threading

    stop = threading.Event()
    stop.set()
    result = processor.run({"provider": "gemini", "delay": 0}, log=lambda *a: None, stop=stop,
                           client=object(), extract_fn=fake_extract)
    assert result["stopped"] and result["ok"] == 0


def test_new_excel_archives_and_keeps_duplicate_detection(data_dir):
    from invoice_reader import excel

    run()
    dest = excel.archive_workbook(config.EXCEL_PATH, config.ARCHIVE_DIR, config.SEEN_PATH)
    assert dest.parent == config.ARCHIVE_DIR and dest.exists()
    assert not config.EXCEL_PATH.exists()

    # the same invoice as "a" after the reset is still a duplicate
    (config.INPUT_DIR / "c.jpg").write_bytes(b"fake")
    result, _ = run()
    assert result["review"] == 1
    wb = load_workbook(config.EXCEL_PATH)
    assert wb.worksheets[0].max_row == 1  # new Excel: header only, nothing valid
    assert wb.worksheets[1].max_row == 2


def test_archive_without_excel_does_nothing(data_dir):
    from invoice_reader import excel

    assert excel.archive_workbook(config.EXCEL_PATH, config.ARCHIVE_DIR, config.SEEN_PATH) is None


def test_archive_names_do_not_collide(data_dir):
    from invoice_reader import excel

    names = set()
    for _ in range(3):
        excel.open_workbook(config.EXCEL_PATH).save(config.EXCEL_PATH)
        names.add(excel.archive_workbook(config.EXCEL_PATH, config.ARCHIVE_DIR, config.SEEN_PATH).name)
    assert len(names) == 3
