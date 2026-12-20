"""Paths, supported file types and user settings (config.json)."""

import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
INPUT_DIR = DATA_DIR / "input"
DONE_DIR = DATA_DIR / "processed"
REVIEW_DIR = DATA_DIR / "needs_review"
EXCEL_PATH = DATA_DIR / "invoices.xlsx"
LOG_PATH = DATA_DIR / "log.txt"
CONFIG_PATH = BASE_DIR / "config.json"  # holds API keys: git-ignored, never share it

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


def api_key(settings: dict, provider: str) -> str:
    """Key from settings, or from the environment variable as a fallback."""
    return settings.get("keys", {}).get(provider) or os.environ.get(KEY_ENV[provider], "")


def model_name(settings: dict, provider: str) -> str:
    return settings.get("model") or os.environ.get("INVOICE_MODEL") or DEFAULT_MODELS[provider]
