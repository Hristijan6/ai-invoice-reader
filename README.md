# AI Invoice Reader

[![tests](https://github.com/Hristijan6/ai-invoice-reader/actions/workflows/tests.yml/badge.svg)](https://github.com/Hristijan6/ai-invoice-reader/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

**Turn invoice PDFs and photos into a clean Excel sheet in seconds, with AI and built-in validation.**

Manual invoice entry takes 3–5 minutes per invoice and is error-prone. AI Invoice Reader reads each
invoice with a multimodal AI model (Google Gemini or Claude), extracts the key fields, checks that the
numbers add up, catches duplicates, and sorts everything into "valid" and "needs review".

![AI Invoice Reader](docs/screenshot.png)

<details>
<summary>Light theme · Macedonian interface</summary>

![Light theme](docs/screenshot-light-mk.png)
</details>

## Features

- **Any layout, any language:** PDF invoices and phone photos (JPG/PNG) in English, German, Macedonian and more, no templates or regex rules
- **Validation:** net + VAT = total, valid date, required fields present
- **Duplicate detection** across runs (supplier tax ID + invoice number), even after starting a new Excel file
- **New Excel:** one click archives the current Excel (`data/archive`, with date and time) and starts a fresh one
- **Review workflow:** suspicious invoices go to a separate folder and Excel sheet, with the reason
- **Resilient:** automatic retries on rate limits, overloaded API (503) or dropped connection; failed files stay queued
- **Two providers:** Google Gemini (free tier for testing) or Claude
- **Secure key storage:** API keys are kept in Windows Credential Manager (macOS Keychain / Linux Secret Service), not in plain text
- **Desktop app** with dark/light theme and Macedonian/English interface, plus a command-line mode
- **Tested:** pytest suite (validation, full pipeline, key storage, generator) on Windows and Linux via GitHub Actions, no API key needed

## How it works

```mermaid
flowchart LR
    A[PDF / JPG / PNG<br>data/input] --> B[AI model<br>Gemini or Claude]
    B -->|JSON fields| C{Validation}
    C -->|valid| D[Sheet: Invoices<br>data/processed]
    C -->|problems| E[Sheet: Needs review<br>data/needs_review]
    B -.->|503 / network| F[Retry 15s → 30s → 60s<br>then keep in input]
```

Extracted fields: supplier, tax ID, invoice number, date, currency, net amount, VAT, total.

## Download (Windows)

From [Releases](https://github.com/Hristijan6/ai-invoice-reader/releases), no Python needed:

- **`AI-Invoice-Reader-Setup-<version>.exe`** (recommended): installer with Start menu and desktop shortcuts,
  no administrator rights needed, uninstall from Windows Settings → Apps
- **`AI-Invoice-Reader.exe`**: single file, nothing to install

Invoices, Excel files and settings are kept in `Documents\AI Invoice Reader` (kept on uninstall).
To keep everything next to the `.exe` instead (USB stick), put an empty file named `portable` beside it.

Windows SmartScreen may warn because the app isn't code-signed: **More info → Run anyway**.

To build it yourself, double-click **`build_exe.bat`** (output in `dist\`; the installer is built too if
[Inno Setup 6](https://jrsoftware.org/isinfo.php) is installed).

## Quick start from source (Windows)

```bat
git clone https://github.com/Hristijan6/ai-invoice-reader.git
cd ai-invoice-reader
pip install -r requirements.txt
```

Or double-click **`install.bat`**: it installs the packages and creates a desktop shortcut.

1. Get a free API key at [aistudio.google.com](https://aistudio.google.com/apikey) ("Get API key", no credit card).
2. Double-click **`app.pyw`**, open **Settings**, paste the key and click **Save key**.
3. Click **Add invoices** and pick files from `samples/`, or use **Help → Create test invoices**.
4. Click **Process invoices**, then **Open Excel**. Click a counter (Valid / Review / Errors) to open its folder.

### Command line

```bat
python -m invoice_reader                  :: uses the key saved in the app
python -m invoice_reader --lang en        :: English log and Excel headers
python tools/make_test_invoices.py 50     :: generate 50 fictional invoices
```

The app stores keys in Windows Credential Manager. They can also come from environment variables
(`GEMINI_API_KEY` / `ANTHROPIC_API_KEY`).
In PowerShell: `$env:GEMINI_API_KEY="your_key"`.

## Sample invoices

`samples/` contains fictional invoices that cover the main cases:

| File | What it tests |
|---|---|
| `01_classic_valid.pdf` | Classic layout, valid |
| `02_modern_valid.pdf` | Different layout and wording, valid |
| `03_modern_eur_5pct.pdf` | EUR invoice with 5% VAT |
| `04_error_wrong_total.pdf` | Total doesn't match net + VAT |
| `05_error_missing_date.pdf` | Missing invoice date |
| `06_error_duplicate_of_01.pdf` | Same invoice as 01 in a different layout |
| `07_phone_photo.jpg` | Tilted, shaded phone photo |
| `08_en_us_usd_sales_tax.pdf` | US invoice in USD with 8.25% sales tax |
| `09_de_eur_mwst.pdf` | German invoice (Rechnung) in EUR with 19% MwSt |
| `10_en_gb_error_wrong_total.pdf` | UK VAT invoice in GBP with a wrong total |

All companies, tax IDs and amounts are made up.

## Project structure

```
ai-invoice-reader/
├── app.pyw                  # double-click to start the desktop app
├── build_exe.bat            # build the Windows .exe (PyInstaller) and installer
├── installer.iss            # Inno Setup installer script
├── install.bat              # install packages + desktop shortcut
├── assets/app.ico           # app icon
├── invoice_reader/
│   ├── gui.py               # CustomTkinter interface
│   ├── processor.py         # pipeline: extract → validate → Excel → sort files
│   ├── extractor.py         # Gemini / Claude calls, prompt, retries
│   ├── validator.py         # number parsing, validation, duplicates
│   ├── excel.py             # Excel output (two sheets)
│   ├── i18n.py              # Macedonian / English strings
│   ├── config.py            # paths, settings, secure key storage
│   ├── testdata.py          # fictional invoice generator
│   └── cli.py               # command-line entry point
├── samples/                 # example invoices (MK, US, UK, DE)
├── tests/                   # pytest suite (run on every push by GitHub Actions)
└── tools/make_test_invoices.py
```

Runtime files (`data/`, `config.json`) are git-ignored. API keys live in the OS secure store, not in the repo folder.

## Tests

```bat
pip install -r requirements-dev.txt
pytest
```

## Privacy

On Google's free tier, submitted content may be used to improve Google's products. Use it only with
test data. For real invoices, use a paid Gemini or Claude API key.

## Roadmap

- [ ] Pull invoices directly from Outlook / Microsoft 365 attachments (Microsoft Graph)
- [ ] Watch-folder mode that processes new invoices automatically
- [ ] Line-item extraction
- [x] Windows `.exe` and installer, built automatically on every release

## На македонски

AI Invoice Reader ги чита PDF фактурите и фотографиите од фактури со вештачка интелигенција, ги вади
податоците (добавувач, ЕДБ, број, датум, износи), проверува дали збирот е точен и дали фактурата е
дупликат, и ги запишува во Excel. Работи и со фактури на англиски, германски и други јазици.
Интерфејсот е на македонски и англиски, а API клучот се чува безбедно во Windows Credential Manager.
Стартување: симни го инсталерот `AI-Invoice-Reader-Setup` од Releases, или двоен клик на `app.pyw`.

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)
