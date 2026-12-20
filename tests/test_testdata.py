"""The fictional invoice generator produces readable PDFs in every layout."""

import pytest

from invoice_reader import testdata
from invoice_reader.validator import to_number


def test_generate_creates_numbered_pdfs(tmp_path, monkeypatch):
    monkeypatch.setattr(testdata, "ALL_DIRS", [tmp_path])
    made = testdata.generate(30, out_dir=tmp_path, seed=7)
    files = sorted(p.name for p in tmp_path.glob("*.pdf"))
    assert len(made) == 30 and len(files) == 30
    assert files[0] == "faktura_01.pdf"
    assert all(p.stat().st_size > 1000 for p in tmp_path.glob("*.pdf"))
    assert {note for _, note in made} <= {"", "duplicate", "missing date", "wrong total"}


def test_numbering_continues_instead_of_overwriting(tmp_path, monkeypatch):
    monkeypatch.setattr(testdata, "ALL_DIRS", [tmp_path])
    testdata.generate(3, out_dir=tmp_path, seed=1)
    made = testdata.generate(2, out_dir=tmp_path, seed=2)
    assert [name for name, _ in made] == ["faktura_04.pdf", "faktura_05.pdf"]


@pytest.mark.parametrize("locale", sorted(testdata.LOCALES))
def test_every_international_layout_renders(tmp_path, locale):
    data = testdata.INTL[locale]
    invoice = dict(layout="intl", locale=locale, number="T-1", date="01/12/2026",
                   supplier=data["suppliers"][0], buyer=data["buyer"], vat_rate=data["tax_rates"][0],
                   currency="", wrong_total=False, items=[(data["items"][0][0], 2, data["items"][0][1])])
    path = tmp_path / f"{locale}.pdf"
    testdata.draw_invoice(path, invoice)
    assert path.stat().st_size > 1000


@pytest.mark.parametrize("raw, expected", [("$983.99", 983.99), ("£2,286.00", 2286.0), ("1.198,33 €", 1198.33)])
def test_currency_symbols_are_parsed(raw, expected):
    assert to_number(raw) == expected
