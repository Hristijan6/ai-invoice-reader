"""
Generates FICTIONAL test invoices (PDF) for trying the app without real data.
All companies, tax IDs and amounts are made up.

About 20% contain a deliberate error (wrong total, missing date or duplicate),
there are two different layouts, and some invoices are in EUR.
Numbering continues from existing files, so nothing is overwritten.
"""

import random
import re
from datetime import date, timedelta
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from .config import DONE_DIR, INPUT_DIR, REVIEW_DIR

OUT_DIR = INPUT_DIR
ALL_DIRS = [INPUT_DIR, DONE_DIR, REVIEW_DIR]
ERROR_RATE = 0.2
INTL_RATE = 0.25  # share of US / UK / German invoices

# Фонт со кирилица: Windows (Arial) или Linux (DejaVu)
FONT_CANDIDATES = [
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ("/Library/Fonts/Arial Unicode.ttf", "/Library/Fonts/Arial Unicode.ttf"),
]
for regular, bold in FONT_CANDIDATES:
    if Path(regular).exists():
        pdfmetrics.registerFont(TTFont("F", regular))
        pdfmetrics.registerFont(TTFont("FB", bold if Path(bold).exists() else regular))
        break
else:
    raise RuntimeError("No font with Cyrillic support found (Arial or DejaVu Sans).")

SUPPLIERS = [
    ("Техноплус ДООЕЛ Скопје", "4030990123456", "ул. Партизанска 12, Скопје"),
    ("Канцеларија Маркет ДОО", "4057001234567", "бул. Илинден 45, Скопје"),
    ("Нет Солушнс ДООЕЛ", "4080012345678", "ул. Маршал Тито 3, Битола"),
    ("Хигиена Про ДОО", "4006008765432", "ул. Гоце Делчев 88, Куманово"),
    ("Сервис Компјутер ДООЕЛ", "4043005551234", "ул. Пиринска 7, Струмица"),
    ("Офис Деко ДОО", "4021007778889", "ул. Кеј 13 Ноември 5, Охрид"),
    ("Енерго Трејд ДООЕЛ", "4065004443332", "ул. Стив Наумов 20, Тетово"),
    ("Принт Центар ДООЕЛ", "4012009990001", "ул. Ленинова 9, Прилеп"),
]
BUYER = ("Пример Сметководство ДООЕЛ", "4030111222333", "ул. Даме Груев 1, Скопје")

ITEMS = [
    ("Хартија А4, 500 листови", 290), ("Тонер за печатач", 3400),
    ("Мрежен кабел Cat6, 50м", 2100), ("Тастатура USB", 750),
    ("Глувче безжично", 690), ("Средство за чистење, 5л", 540),
    ("Одржување на мрежа, месечно", 6000), ("Рутер MikroTik hAP", 4900),
    ("Папки за документи, 10 ком.", 320), ("Лиценца за антивирус, 1 год.", 1800),
    ("Монитор 24 инчи", 8900), ("Кафе во зрно, 1кг", 1150),
    ("Сервис на клима уред", 2500), ("Печатење летоци, 1000 ком.", 4200),
    ("UPS 1500VA", 7400), ("Канцелариски стол", 6300),
]


def fmt(x: float) -> str:
    """1234.5 -> 1.234,50 (македонски формат)"""
    return f"{x:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def totals(items, vat_rate, wrong_total):
    net = sum(q * p for _, q, p in items)
    vat = round(net * vat_rate, 2)
    total = net + vat + (random.choice([1000, 1500, 250, -500]) if wrong_total else 0)
    return net, vat, total


# ---------- Изглед А: класичен ----------
def layout_classic(c, inv):
    w, h = A4
    s = inv["supplier"]
    c.setFont("FB", 16)
    c.drawString(20 * mm, h - 25 * mm, s[0])
    c.setFont("F", 9)
    c.drawString(20 * mm, h - 31 * mm, s[2])
    c.drawString(20 * mm, h - 36 * mm, f"ЕДБ: {s[1]}")

    c.setFont("FB", 20)
    c.drawRightString(w - 20 * mm, h - 25 * mm, "ФАКТУРА")
    c.setFont("F", 10)
    c.drawRightString(w - 20 * mm, h - 32 * mm, f"Број: {inv['number']}")
    if inv["date"]:
        c.drawRightString(w - 20 * mm, h - 38 * mm, f"Датум: {inv['date']}")

    c.setFont("FB", 10)
    c.drawString(20 * mm, h - 52 * mm, "Купувач:")
    c.setFont("F", 10)
    c.drawString(20 * mm, h - 58 * mm, BUYER[0])
    c.drawString(20 * mm, h - 63 * mm, f"{BUYER[2]}   ЕДБ: {BUYER[1]}")

    y = h - 80 * mm
    c.setFont("FB", 9)
    for x, t in [(20, "Опис"), (115, "Кол."), (135, "Цена"), (165, "Износ")]:
        c.drawString(x * mm, y, t)
    c.line(20 * mm, y - 2 * mm, w - 20 * mm, y - 2 * mm)
    c.setFont("F", 9)
    for name, qty, price in inv["items"]:
        y -= 7 * mm
        c.drawString(20 * mm, y, name)
        c.drawString(115 * mm, y, str(qty))
        c.drawString(135 * mm, y, fmt(price))
        c.drawString(165 * mm, y, fmt(qty * price))

    net, vat, total = totals(inv["items"], inv["vat_rate"], inv["wrong_total"])
    y -= 12 * mm
    c.line(100 * mm, y + 5 * mm, w - 20 * mm, y + 5 * mm)
    for label, value, font in [
        ("Износ без ДДВ:", net, "F"),
        (f"ДДВ {int(inv['vat_rate'] * 100)}%:", vat, "F"),
        ("ВКУПНО ЗА ПЛАЌАЊЕ:", total, "FB"),
    ]:
        c.setFont(font, 10)
        c.drawString(100 * mm, y, label)
        c.drawRightString(w - 20 * mm, y, f"{fmt(value)} {inv['currency']}")
        y -= 7 * mm


# ---------- Изглед Б: модерен, со лента и други зборови ----------
def layout_modern(c, inv):
    w, h = A4
    s = inv["supplier"]
    c.setFillColorRGB(0.12, 0.31, 0.47)
    c.rect(0, h - 40 * mm, w, 40 * mm, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("FB", 22)
    c.drawString(20 * mm, h - 20 * mm, "Сметка-фактура")
    c.setFont("F", 10)
    c.drawString(20 * mm, h - 28 * mm, f"Бр. {inv['number']}")
    if inv["date"]:
        c.drawString(20 * mm, h - 34 * mm, f"Издадена на: {inv['date']}")
    c.setFont("FB", 11)
    c.drawRightString(w - 20 * mm, h - 20 * mm, s[0])
    c.setFont("F", 9)
    c.drawRightString(w - 20 * mm, h - 26 * mm, s[2])
    c.drawRightString(w - 20 * mm, h - 31 * mm, f"Даночен број: {s[1]}")

    c.setFillColorRGB(0, 0, 0)
    c.setFont("F", 9)
    c.drawString(20 * mm, h - 52 * mm, "ИЗДАДЕНА НА:")
    c.setFont("FB", 10)
    c.drawString(20 * mm, h - 58 * mm, BUYER[0])
    c.setFont("F", 9)
    c.drawString(20 * mm, h - 63 * mm, BUYER[2])
    c.drawString(20 * mm, h - 68 * mm, f"Даночен број: {BUYER[1]}")

    y = h - 85 * mm
    c.setFillColorRGB(0.93, 0.95, 0.97)
    c.rect(20 * mm, y - 3 * mm, w - 40 * mm, 8 * mm, fill=1, stroke=0)
    c.setFillColorRGB(0, 0, 0)
    c.setFont("FB", 9)
    for x, t in [(23, "Бр."), (33, "Артикл / услуга"), (120, "Количина"),
                 (145, "Ед. цена"), (170, "Вредност")]:
        c.drawString(x * mm, y, t)
    c.setFont("F", 9)
    for i, (name, qty, price) in enumerate(inv["items"], start=1):
        y -= 8 * mm
        c.drawString(23 * mm, y, str(i))
        c.drawString(33 * mm, y, name)
        c.drawString(120 * mm, y, f"{qty} ком.")
        c.drawString(145 * mm, y, fmt(price))
        c.drawString(170 * mm, y, fmt(qty * price))

    net, vat, total = totals(inv["items"], inv["vat_rate"], inv["wrong_total"])
    y -= 15 * mm
    for label, value in [("Даночна основица", net),
                         (f"Пресметан ДДВ ({int(inv['vat_rate'] * 100)}%)", vat)]:
        c.setFont("F", 10)
        c.drawString(110 * mm, y, label)
        c.drawRightString(w - 20 * mm, y, fmt(value))
        y -= 7 * mm
    c.setFillColorRGB(0.12, 0.31, 0.47)
    c.rect(105 * mm, y - 4 * mm, w - 125 * mm, 10 * mm, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("FB", 11)
    c.drawString(110 * mm, y, f"Вкупен износ ({inv['currency']})")
    c.drawRightString(w - 22 * mm, y, fmt(total))
    c.setFillColorRGB(0, 0, 0)


# ---------- Layout C: international (US / UK / German) ----------
LOCALES = {
    "en_us": dict(title="INVOICE", number="Invoice #", date="Invoice date", from_="From", bill_to="Bill to",
                  tax_id="EIN", desc="Description", qty="Qty", price="Unit price", amount="Amount",
                  subtotal="Subtotal", tax="Sales tax", total="Total due", date_fmt="%m/%d/%Y",
                  money=lambda x: f"${x:,.2f}",
                  footer="Payment due within 30 days. Thank you for your business!  TEST INVOICE: fictional data."),
    "en_gb": dict(title="TAX INVOICE", number="Invoice no.", date="Date", from_="From", bill_to="Invoice to",
                  tax_id="VAT reg. no.", desc="Description", qty="Qty", price="Unit price", amount="Net",
                  subtotal="Net total", tax="VAT", total="Total due", date_fmt="%d/%m/%Y",
                  money=lambda x: f"£{x:,.2f}",
                  footer="Payment terms: 14 days.  TEST INVOICE: fictional data."),
    "de": dict(title="RECHNUNG", number="Rechnungsnr.", date="Rechnungsdatum", from_="Absender",
               bill_to="Rechnungsempfänger", tax_id="USt-IdNr.", desc="Beschreibung", qty="Menge",
               price="Einzelpreis", amount="Gesamt", subtotal="Nettobetrag", tax="MwSt.", total="Gesamtbetrag",
               date_fmt="%d.%m.%Y", money=lambda x: f"{fmt(x)} €",
               footer="Zahlbar innerhalb von 14 Tagen ohne Abzug.  TESTRECHNUNG: fiktive Daten."),
}
INTL = {
    "en_us": dict(
        suppliers=[("Brightline Software LLC", "84-1234567", ["1200 Congress Ave, Suite 400", "Austin, TX 78701"]),
                   ("Summit Ridge IT Services Inc.", "47-9876543", ["88 Pine Street", "Denver, CO 80202"])],
        buyer=("Northwind Accounting Inc.", ["55 Market Street", "San Francisco, CA 94105"]),
        items=[("Cloud hosting, monthly", 249.0), ("IT support (hours)", 85.0), ("Laptop setup and config", 120.0),
               ("Microsoft 365 Business license", 12.5), ("Network security audit", 450.0),
               ("Backup storage 2 TB, monthly", 39.0)],
        tax_rates=[0.0825, 0.0725, 0.06]),
    "en_gb": dict(
        suppliers=[("Harbour & Finch Ltd", "GB 123 4567 89", ["14 Wharf Road", "Bristol BS1 4RN"]),
                   ("Thistle Office Supplies Ltd", "GB 987 6543 21", ["3 Rose Street", "Edinburgh EH2 2PR"])],
        buyer=("Kestrel Design Studio Ltd", ["21 Clerkenwell Road", "London EC1M 5RN"]),
        items=[("Website maintenance, monthly", 180.0), ("Ergonomic office chair", 245.0), ("Printer toner set", 64.0),
               ("Consulting (hours)", 95.0), ("Wi-Fi access point", 139.0)],
        tax_rates=[0.20]),
    "de": dict(
        suppliers=[("Nordwerk GmbH", "DE298765431", ["Friedrichstraße 112", "10117 Berlin"]),
                   ("Alpenblick Systemhaus GmbH", "DE312456789", ["Leopoldstraße 31", "80802 München"])],
        buyer=("Albrecht Steuerberatung", ["Marienplatz 4", "80331 München"]),
        items=[("Wartung Netzwerk, monatlich", 390.0), ("Lizenz Buchhaltungssoftware", 79.0),
               ("Vor-Ort-Service (Stunden)", 95.0), ("Druckerpatronen, Set", 34.9), ("Monitor 27 Zoll", 289.0)],
        tax_rates=[0.19, 0.07]),
}


def layout_intl(c, inv):
    w, h = A4
    L = LOCALES[inv["locale"]]
    name, tax_id, address = inv["supplier"]
    money = L["money"]

    # logo block with initials
    initials = "".join(word[0] for word in name.split() if word[0].isalpha())[:2].upper()
    c.setFillColorRGB(0.09, 0.45, 0.42)
    c.roundRect(20 * mm, h - 38 * mm, 18 * mm, 18 * mm, 3 * mm, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("FB", 15)
    c.drawCentredString(29 * mm, h - 31.5 * mm, initials)
    c.setFillColorRGB(0, 0, 0)
    c.setFont("FB", 13)
    c.drawString(42 * mm, h - 25 * mm, name)
    c.setFont("F", 9)
    for i, line in enumerate(address + [f"{L['tax_id']}: {tax_id}"]):
        c.drawString(42 * mm, h - (31 + i * 4.5) * mm, line)

    c.setFillColorRGB(0.09, 0.45, 0.42)
    c.setFont("FB", 24)
    c.drawRightString(w - 20 * mm, h - 27 * mm, L["title"])
    c.setFillColorRGB(0, 0, 0)
    c.setFont("F", 10)
    c.drawRightString(w - 20 * mm, h - 35 * mm, f"{L['number']} {inv['number']}")
    if inv["date"]:
        c.drawRightString(w - 20 * mm, h - 40.5 * mm, f"{L['date']}: {inv['date']}")

    buyer, buyer_address = inv["buyer"]
    c.setFont("FB", 9)
    c.drawString(20 * mm, h - 60 * mm, L["bill_to"].upper())
    c.setFont("F", 10)
    for i, line in enumerate([buyer] + buyer_address):
        c.drawString(20 * mm, h - (66 + i * 5) * mm, line)

    y = h - 92 * mm
    c.setFillColorRGB(0.09, 0.45, 0.42)
    c.rect(20 * mm, y - 2.5 * mm, w - 40 * mm, 8 * mm, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("FB", 9)
    c.drawString(23 * mm, y, L["desc"])
    c.drawRightString(128 * mm, y, L["qty"])
    c.drawRightString(158 * mm, y, L["price"])
    c.drawRightString(w - 23 * mm, y, L["amount"])
    c.setFillColorRGB(0, 0, 0)
    c.setFont("F", 9)
    for i, (desc, qty, price) in enumerate(inv["items"]):
        y -= 8 * mm
        if i % 2:
            c.setFillColorRGB(0.95, 0.97, 0.97)
            c.rect(20 * mm, y - 2.5 * mm, w - 40 * mm, 8 * mm, fill=1, stroke=0)
            c.setFillColorRGB(0, 0, 0)
        c.drawString(23 * mm, y, desc)
        c.drawRightString(128 * mm, y, str(qty))
        c.drawRightString(158 * mm, y, money(price))
        c.drawRightString(w - 23 * mm, y, money(qty * price))

    net, vat, total = totals(inv["items"], inv["vat_rate"], inv["wrong_total"])
    y -= 16 * mm
    rate = f"{inv['vat_rate'] * 100:g}".replace(".", "," if inv["locale"] == "de" else ".")
    for label, value in ((L["subtotal"], net), (f"{L['tax']} ({rate}%)", vat)):
        c.drawString(125 * mm, y, label)
        c.drawRightString(w - 23 * mm, y, money(value))
        y -= 6.5 * mm
    c.line(125 * mm, y + 3.5 * mm, w - 20 * mm, y + 3.5 * mm)
    c.setFont("FB", 11)
    c.drawString(125 * mm, y - 2 * mm, L["total"])
    c.drawRightString(w - 23 * mm, y - 2 * mm, money(total))


def draw_invoice(path, inv):
    c = canvas.Canvas(str(path), pagesize=A4)
    layout = {"modern": layout_modern, "intl": layout_intl}.get(inv["layout"], layout_classic)
    layout(c, inv)
    c.setFont("F", 8)
    footer = (LOCALES[inv["locale"]]["footer"] if inv["layout"] == "intl"
              else "Рок на плаќање: 15 дена.  ТЕСТ ФАКТУРА: измислени податоци.")
    c.drawString(20 * mm, 20 * mm, footer)
    c.save()


# ---------- Генерирање ----------
def next_index() -> int:
    """Најголемиот постоечки број faktura_XX во сите папки + 1."""
    highest = 0
    for folder in ALL_DIRS:
        if folder.exists():
            for f in folder.glob("faktura_*.pdf"):
                m = re.match(r"faktura_(\d+)", f.stem)
                if m:
                    highest = max(highest, int(m.group(1)))
    return highest + 1


def random_date() -> str:
    """Случаен датум во последните 120 дена (никогаш во иднина)."""
    d = date.today() - timedelta(days=random.randint(0, 120))
    return d.strftime("%d.%m.%Y")


def random_intl_invoice() -> dict:
    locale = random.choice(list(INTL))
    data = INTL[locale]
    d = date.today() - timedelta(days=random.randint(0, 120))
    prefix = {"en_us": "INV-", "en_gb": "HF-", "de": "RE-"}[locale]
    return dict(
        layout="intl", locale=locale,
        number=f"{prefix}{d.year}-{random.randint(100, 999)}",
        date=d.strftime(LOCALES[locale]["date_fmt"]),
        supplier=random.choice(data["suppliers"]), buyer=data["buyer"],
        items=[(n, random.randint(1, 8), p) for n, p in random.sample(data["items"], random.randint(1, 4))],
        vat_rate=random.choice(data["tax_rates"]), currency="", wrong_total=False,
    )


def random_invoice() -> dict:
    if random.random() < INTL_RATE:
        return random_intl_invoice()
    euro = random.random() < 0.1
    items = [(n, random.randint(1, 6), p) for n, p in random.sample(ITEMS, random.randint(1, 5))]
    return dict(
        number=f"{random.randint(100, 9999)}/{date.today().year}",
        date=random_date(),
        supplier=random.choice(SUPPLIERS),
        items=[(n, q, round(p / 61.5, 2)) for n, q, p in items] if euro else items,
        vat_rate=random.choice([0.18, 0.05]) if euro else random.choice([0.18, 0.18, 0.18, 0.05]),
        currency="EUR" if euro else random.choice(["ден.", "МКД"]),
        layout=random.choice(["classic", "modern"]),
        wrong_total=False,
    )


def generate(count: int = 12, out_dir=None, seed=None) -> list:
    """Create `count` invoices; returns [(filename, deliberate_error_or_empty), ...]."""
    if seed is not None:
        random.seed(seed)
    out_dir = out_dir or OUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    start = next_index()
    made, batch = [], []
    for i in range(start, start + count):
        inv = random_invoice()
        note = ""
        if random.random() < ERROR_RATE:
            kind = random.choice(["wrong_total", "no_date", "duplicate"])
            if kind == "duplicate" and batch:
                inv = dict(random.choice(batch))
                if inv["layout"] != "intl":
                    inv["layout"] = random.choice(["classic", "modern"])
                note = "duplicate"
            elif kind == "no_date":
                inv["date"] = None
                note = "missing date"
            else:
                inv["wrong_total"] = True
                note = "wrong total"
        batch.append(inv)
        name = f"faktura_{i:02d}.pdf"
        draw_invoice(out_dir / name, inv)
        made.append((name, note))
    return made
