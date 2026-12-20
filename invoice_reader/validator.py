"""Parsing and validation of the fields the AI returns."""

import json
from datetime import datetime

from .i18n import t

FIELDS = (
    "supplier_name", "supplier_tax_id", "invoice_number", "invoice_date",
    "currency", "net_amount", "vat_amount", "total_amount",
)
AMOUNTS = ("net_amount", "vat_amount", "total_amount")
REQUIRED = ("supplier_name", "invoice_number", "invoice_date", "total_amount")
TOLERANCE = 1.0  # allowed rounding difference when checking net + VAT = total


def parse_json(text: str) -> dict:
    """Extract the JSON object from a reply, even if it is wrapped in ```json or prose."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"No JSON in reply: {text[:200]}")
    return json.loads(text[start : end + 1])


def to_number(value):
    """Accepts 1234.5, "1.234,50", "1234,50 ден." and returns a float (or None)."""
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value)
    for junk in (" ", "\u00a0", "ден.", "ден", "MKD", "EUR", "USD", "GBP", "€", "$", "£"):
        s = s.replace(junk, "")
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):  # 1.234,56
            s = s.replace(".", "").replace(",", ".")
        else:  # 1,234.56
            s = s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def normalize(data: dict) -> dict:
    clean = {field: data.get(field) for field in FIELDS}
    for field in AMOUNTS:
        clean[field] = to_number(clean[field])
    for field in FIELDS:
        if isinstance(clean[field], str):
            clean[field] = clean[field].strip() or None
    return clean


def duplicate_key(data: dict):
    supplier = str(data.get("supplier_tax_id") or data.get("supplier_name") or "").strip().lower()
    number = str(data.get("invoice_number") or "").strip().lower()
    return (supplier, number) if supplier and number else None


def validate(data: dict, existing_keys: set, today: datetime = None) -> list:
    """Returns a list of (code, params) problems; empty list means the invoice is valid."""
    today = today or datetime.now()
    problems = []
    for field in REQUIRED:
        if data.get(field) in (None, ""):
            problems.append(("missing", {"field": t(f"col_{field}")}))

    raw_date = data.get("invoice_date")
    if raw_date:
        try:
            if datetime.strptime(str(raw_date), "%Y-%m-%d") > today:
                problems.append(("future_date", {}))
        except ValueError:
            problems.append(("bad_date", {"value": raw_date}))

    net, vat, total = (data.get(k) for k in AMOUNTS)
    if None not in (net, vat, total) and abs(net + vat - total) > TOLERANCE:
        problems.append(("sum", {"net": f"{net:,.2f}", "vat": f"{vat:,.2f}", "total": f"{total:,.2f}"}))

    key = duplicate_key(data)
    if key and key in existing_keys:
        problems.append(("duplicate", {}))
    return problems


def describe(problems: list) -> str:
    return "; ".join(t(f"p_{code}", **params) for code, params in problems)
