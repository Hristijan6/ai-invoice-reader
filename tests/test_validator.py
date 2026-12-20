from datetime import datetime

import pytest

from invoice_reader.i18n import set_language
from invoice_reader.validator import describe, duplicate_key, normalize, parse_json, to_number, validate

TODAY = datetime(2026, 12, 20)


@pytest.fixture(autouse=True)
def english():
    set_language("en")


def invoice(**changes):
    data = {
        "supplier_name": "Техноплус ДООЕЛ", "supplier_tax_id": "4030990123456",
        "invoice_number": "1042/2026", "invoice_date": "2026-11-12", "currency": "MKD",
        "net_amount": 1000.0, "vat_amount": 180.0, "total_amount": 1180.0,
    }
    data.update(changes)
    return data


@pytest.mark.parametrize("raw, expected", [
    (1180, 1180.0), ("1180", 1180.0), ("1.234,50", 1234.5), ("1,234.50", 1234.5),
    ("1234,50", 1234.5), ("18.939,00 ден.", 18939.0), ("480 EUR", 480.0), (None, None),
    ("", None), ("n/a", None),
])
def test_to_number(raw, expected):
    assert to_number(raw) == expected


def test_parse_json_handles_code_fences_and_prose():
    assert parse_json('Here you go:\n```json\n{"a": 1}\n```') == {"a": 1}


def test_parse_json_without_json_raises():
    with pytest.raises(ValueError):
        parse_json("sorry, no data")


def test_normalize_converts_amounts_and_blank_strings():
    data = normalize({"net_amount": "1.000,00", "supplier_name": "  ", "extra": "ignored"})
    assert data["net_amount"] == 1000.0
    assert data["supplier_name"] is None
    assert "extra" not in data


def test_valid_invoice_has_no_problems():
    assert validate(invoice(), set(), today=TODAY) == []


def test_rounding_difference_is_tolerated():
    assert validate(invoice(total_amount=1180.6), set(), today=TODAY) == []


def test_wrong_total_is_flagged():
    problems = validate(invoice(total_amount=2680.0), set(), today=TODAY)
    assert [code for code, _ in problems] == ["sum"]
    assert "Totals don't match" in describe(problems)


def test_missing_required_fields_are_flagged():
    problems = validate(invoice(invoice_date=None, supplier_name=""), set(), today=TODAY)
    assert sorted(code for code, _ in problems) == ["missing", "missing"]
    assert "Missing: Date" in describe(problems)


def test_future_and_invalid_dates():
    assert validate(invoice(invoice_date="2027-01-05"), set(), today=TODAY)[0][0] == "future_date"
    assert validate(invoice(invoice_date="12.11.2026"), set(), today=TODAY)[0][0] == "bad_date"


def test_duplicate_detection_uses_tax_id_and_number():
    seen = {duplicate_key(invoice())}
    assert validate(invoice(), seen, today=TODAY)[0][0] == "duplicate"
    assert validate(invoice(invoice_number="9999/2026"), seen, today=TODAY) == []


def test_duplicate_key_falls_back_to_supplier_name():
    assert duplicate_key(invoice(supplier_tax_id=None)) == ("техноплус дооел", "1042/2026")
    assert duplicate_key(invoice(invoice_number=None)) is None


def test_messages_in_macedonian():
    set_language("mk")
    assert describe([("duplicate", {})]) == "Дупликат: фактурата веќе е внесена"
