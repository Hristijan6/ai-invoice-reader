"""Paths, supported file types and user settings (config.json)."""

import json
import os
import sys
from pathlib import Path


APP_NAME = "AI Invoice Reader"


def _documents_dir() -> Path:
    """The user's Documents folder (follows OneDrive / folder redirection on Windows)."""
    if sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes

            buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
            if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0 and buf.value:  # CSIDL_PERSONAL
                return Path(buf.value)
        except Exception:  # noqa: BLE001 - fall back to the usual location
            pass
    return Path.home() / "Documents"


def _base_dir() -> Path:
    """Folder for data/ and config.json.

    - From source: the project folder.
    - As an .exe: Documents\\AI Invoice Reader, because an installed program's own
      folder is not meant for user data (and PyInstaller's unpack folder is deleted
      on exit). Portable mode keeps the data next to the .exe: when a data folder or
      a file named "portable" is already there (e.g. from version 1.2.0).
    """
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        if (exe_dir / "data").is_dir() or (exe_dir / "portable").exists():
            return exe_dir
        return _documents_dir() / APP_NAME
    return Path(__file__).resolve().parent.parent


BASE_DIR = _base_dir()
DATA_DIR = BASE_DIR / "data"
INPUT_DIR = DATA_DIR / "input"
DONE_DIR = DATA_DIR / "processed"
REVIEW_DIR = DATA_DIR / "needs_review"
EXCEL_PATH = DATA_DIR / "invoices.xlsx"
ARCHIVE_DIR = DATA_DIR / "archive"  # old Excel files after "New Excel"
SEEN_PATH = DATA_DIR / "seen.json"  # duplicate keys of every valid invoice, kept across resets
LOG_PATH = DATA_DIR / "log.txt"
CONFIG_PATH = BASE_DIR / "config.json"  # settings (git-ignored); API keys only if no secure store
KEYRING_SERVICE = "ai-invoice-reader"

SUPPORTED_TYPES = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}

PROVIDERS = ("gemini", "claude")
DEFAULT_MODELS = {"gemini": "gemini-3.5-flash", "claude": "claude-haiku-5-5"}
KEY_ENV = {"gemini": "GEMINI_API_KEY", "claude": "ANTHROPIC_API_KEY"}

DEFAULTS = {
    "language": "mk",
    "theme": "dark",
    "provider": "gemini",
    "model": "",
    "delay": 7,
    "keys": {},
}


def ensure_dirs() -> None:
    for folder in (INPUT_DIR, DONE_DIR, REVIEW_DIR):
        folder.mkdir(parents=True, exist_ok=True)


def pending_files() -> list:
    if not INPUT_DIR.exists():
        return []
    return sorted(p for p in INPUT_DIR.iterdir() if p.suffix.lower() in SUPPORTED_TYPES)


def load_settings() -> dict:
    settings = json.loads(json.dumps(DEFAULTS))
    try:
        settings.update(json.loads(CONFIG_PATH.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        pass
    return settings


def save_settings(settings: dict) -> None:
    CONFIG_PATH.write_text(json.dumps(settings, indent=2, ensure_ascii=False), encoding="utf-8")


# ---------------------------------------------------------------- API keys
# Keys are stored in the operating system's secure store (Windows Credential Manager,
# macOS Keychain, Secret Service on Linux) through the `keyring` package.
# If no secure store is available, they fall back to config.json.

def secure_store_available() -> bool:
    try:
        import keyring

        return keyring.get_keyring().priority > 0  # the "fail" backend has priority 0
    except Exception:  # noqa: BLE001 - keyring not installed or broken backend
        return False


def _kr_get(provider: str):
    import keyring

    return keyring.get_password(KEYRING_SERVICE, provider)


def _kr_set(provider: str, key: str) -> None:
    import keyring

    if key:
        keyring.set_password(KEYRING_SERVICE, provider, key)
    else:
        try:
            keyring.delete_password(KEYRING_SERVICE, provider)
        except Exception:  # noqa: BLE001 - nothing stored yet
            pass


def api_key(settings: dict, provider: str) -> str:
    """Secure store first, then config.json, then the environment variable."""
    if secure_store_available():
        try:
            key = _kr_get(provider)
            if key:
                return key
        except Exception:  # noqa: BLE001
            pass
    return settings.get("keys", {}).get(provider) or os.environ.get(KEY_ENV[provider], "")


def set_api_key(settings: dict, provider: str, key: str) -> str:
    """Save a key; returns "secure" (OS secure store) or "file" (config.json fallback)."""
    key = key.strip()
    if secure_store_available():
        try:
            _kr_set(provider, key)
            settings.get("keys", {}).pop(provider, None)
            save_settings(settings)
            return "secure"
        except Exception:  # noqa: BLE001 - fall back to the file
            pass
    settings.setdefault("keys", {})[provider] = key
    save_settings(settings)
    return "file"


def migrate_keys(settings: dict) -> None:
    """Move keys saved in config.json by older versions into the secure store."""
    if not settings.get("keys") or not secure_store_available():
        return
    for provider, key in list(settings["keys"].items()):
        try:
            _kr_set(provider, key)
            del settings["keys"][provider]
        except Exception:  # noqa: BLE001 - keep it in the file
            pass
    save_settings(settings)


def model_name(settings: dict, provider: str) -> str:
    return settings.get("model") or os.environ.get("INVOICE_MODEL") or DEFAULT_MODELS[provider]
