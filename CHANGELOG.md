# Changelog

All notable changes to this project. Versions follow [semantic versioning](https://semver.org/):
MAJOR.MINOR.PATCH, where MINOR adds features and PATCH only fixes bugs.

## [1.3.0] - 2026-12-22

### Added
- Windows installer (`AI-Invoice-Reader-Setup-<version>.exe`, Inno Setup): installs for the current user without
  administrator rights, adds Start menu and optional desktop shortcuts, and can be uninstalled from Windows Settings
- The release workflow builds the installer next to the single-file `.exe`, and can be run by hand for a test build
- `build_exe.bat` also builds the installer when Inno Setup 6 is installed

### Changed
- The `.exe` keeps invoices, Excel files and settings in `Documents\AI Invoice Reader`, so they survive
  reinstalls and uninstalling. Portable mode: if a `data` folder (from 1.2.0) or a file named `portable` is next
  to the `.exe`, the data stays there

## [1.2.0] - 2026-12-21

### Added
- Windows `.exe` build: `build_exe.bat` builds a single-file app with its own icon and a desktop shortcut
- GitHub Actions release workflow: pushing a `v*` tag builds the `.exe` and attaches it to a GitHub release
- `install.bat` for running from source (installs packages, creates a desktop shortcut)
- **New Excel** button: moves the current Excel file to `data/archive` with a timestamp, so the next run starts an empty one
- Duplicate keys are also kept in `data/seen.json`, so duplicates are still caught after a new Excel is started

### Changed
- As an `.exe`, `data/` and `config.json` are kept next to the `.exe`

## [1.1.0] - 2026-12-20

### Added
- International sample invoices: US (USD, sales tax), German (EUR, MwSt) and UK (GBP, VAT, with a wrong total)
- The test invoice generator now also creates US / UK / German invoices (about 25%)
- API keys are stored in Windows Credential Manager (or the macOS / Linux secure store) instead of `config.json`;
  keys saved by 1.0.0 are moved there automatically
- GitHub Actions runs the test suite on Windows and Linux (Python 3.11 and 3.12) on every push
- Tests for key storage and the invoice generator (36 tests in total)

### Changed
- Amounts with `$`, `£`, `USD` and `GBP` are parsed correctly

## [1.0.0] - 2026-12-20

### Added
- First release: desktop app (CustomTkinter) and command line
- Extraction from PDF, JPG and PNG invoices with Google Gemini or Claude
- Validation of totals, dates and required fields; duplicate detection
- Excel output with "Invoices" and "Needs review" sheets; files sorted into folders
- Automatic retries on rate limits, overloaded API and network errors
- Macedonian / English interface, dark and light theme
