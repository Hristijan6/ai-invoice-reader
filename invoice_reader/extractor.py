"""Sends an invoice (PDF or image) to an AI model and returns the extracted fields."""

import base64
import time

from .config import SUPPORTED_TYPES
from .validator import normalize, parse_json

PROMPT = """You are reading an invoice. It can be in any language and any layout.
Extract the fields below and return ONLY a JSON object, with no other text:

{
  "supplier_name": "name of the company that ISSUED the invoice",
  "supplier_tax_id": "tax ID / VAT number of the supplier (in North Macedonia: ЕДБ / даночен број)",
  "invoice_number": "invoice number",
  "invoice_date": "issue date as YYYY-MM-DD",
  "currency": "ISO currency code, e.g. MKD, EUR, USD (ден. or МКД means MKD)",
  "net_amount": amount before VAT as a number,
  "vat_amount": VAT amount as a number,
  "total_amount": total amount payable as a number
}

Rules:
- Return numbers as plain numbers with a dot for decimals (1.234,50 -> 1234.50).
- If a field is not on the invoice, use null. Never invent values.
- Do not calculate values that are not printed on the invoice."""

RETRY_WAITS = [15, 30, 60]  # seconds to wait before each retry


def make_client(provider: str, api_key: str):
    if not api_key:
        raise RuntimeError("API key missing")
    if provider == "gemini":
        from google import genai

        return genai.Client(api_key=api_key)
    if provider == "claude":
        import anthropic

        return anthropic.Anthropic(api_key=api_key)
    raise RuntimeError(f"Unknown provider: {provider}")


def _ask_gemini(client, model: str, data: bytes, mime: str) -> str:
    from google.genai import types

    response = client.models.generate_content(
        model=model,
        contents=[types.Part.from_bytes(data=data, mime_type=mime), PROMPT],
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return response.text


def _ask_claude(client, model: str, data: bytes, mime: str) -> str:
    encoded = base64.standard_b64encode(data).decode("ascii")
    block_type = "document" if mime == "application/pdf" else "image"
    response = client.messages.create(
        model=model,
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": [
                {"type": block_type,
                 "source": {"type": "base64", "media_type": mime, "data": encoded}},
                {"type": "text", "text": PROMPT},
            ],
        }],
    )
    return "".join(block.text for block in response.content if block.type == "text")


def extract(path, client, provider: str, model: str, on_retry=None, waits=None) -> dict:
    """Extract fields from one invoice file, retrying on temporary errors (503, 429, network)."""
    mime = SUPPORTED_TYPES[path.suffix.lower()]
    data = path.read_bytes()
    ask = _ask_gemini if provider == "gemini" else _ask_claude
    waits = RETRY_WAITS if waits is None else waits

    for attempt, wait in enumerate(list(waits) + [None], start=1):
        try:
            return normalize(parse_json(ask(client, model, data, mime)))
        except Exception as e:  # noqa: BLE001 - any failure is retried, then re-raised
            if wait is None:
                raise
            if on_retry:
                on_retry(attempt, str(e)[:90], wait)
            time.sleep(wait)
