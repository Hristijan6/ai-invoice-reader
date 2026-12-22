"""API key storage: OS secure store with a config.json fallback (keyring is faked)."""

import json

import pytest

from invoice_reader import config


@pytest.fixture
def cfg(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_PATH", tmp_path / "config.json")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    return tmp_path / "config.json"


@pytest.fixture
def vault(monkeypatch):
    """A fake secure store (stands in for Windows Credential Manager)."""
    store = {}
    monkeypatch.setattr(config, "secure_store_available", lambda: True)
    monkeypatch.setattr(config, "_kr_get", lambda provider: store.get(provider))

    def fake_set(provider, key):
        if key:
            store[provider] = key
        else:
            store.pop(provider, None)

    monkeypatch.setattr(config, "_kr_set", fake_set)
    return store


def test_key_goes_to_secure_store_not_file(cfg, vault):
    settings = config.load_settings()
    assert config.set_api_key(settings, "gemini", "  secret-123 ") == "secure"
    assert vault == {"gemini": "secret-123"}
    assert "secret-123" not in cfg.read_text(encoding="utf-8")
    assert config.api_key(settings, "gemini") == "secret-123"


def test_fallback_to_file_without_secure_store(cfg, monkeypatch):
    monkeypatch.setattr(config, "secure_store_available", lambda: False)
    settings = config.load_settings()
    assert config.set_api_key(settings, "gemini", "secret-123") == "file"
    assert json.loads(cfg.read_text(encoding="utf-8"))["keys"]["gemini"] == "secret-123"
    assert config.api_key(config.load_settings(), "gemini") == "secret-123"


def test_old_keys_are_migrated_out_of_config_json(cfg, vault):
    cfg.write_text(json.dumps({"keys": {"gemini": "old-key"}}), encoding="utf-8")
    settings = config.load_settings()
    config.migrate_keys(settings)
    assert vault == {"gemini": "old-key"}
    assert "old-key" not in cfg.read_text(encoding="utf-8")


def test_environment_variable_is_last_resort(cfg, monkeypatch):
    monkeypatch.setattr(config, "secure_store_available", lambda: False)
    monkeypatch.setenv("GEMINI_API_KEY", "from-env")
    assert config.api_key(config.load_settings(), "gemini") == "from-env"


def _freeze(monkeypatch, tmp_path):
    import sys

    exe_dir = tmp_path / "app"
    exe_dir.mkdir()
    exe = exe_dir / "AI Invoice Reader.exe"
    exe.write_bytes(b"")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(exe))
    return exe_dir


def test_installed_exe_keeps_data_in_documents(monkeypatch, tmp_path):
    from invoice_reader import config

    _freeze(monkeypatch, tmp_path)
    monkeypatch.setattr(config, "_documents_dir", lambda: tmp_path / "Documents")
    assert config._base_dir() == tmp_path / "Documents" / "AI Invoice Reader"


def test_portable_exe_with_existing_data_keeps_it_next_to_exe(monkeypatch, tmp_path):
    from invoice_reader import config

    exe_dir = _freeze(monkeypatch, tmp_path)
    (exe_dir / "data").mkdir()
    assert config._base_dir() == exe_dir.resolve()


def test_portable_marker_keeps_data_next_to_exe(monkeypatch, tmp_path):
    from invoice_reader import config

    exe_dir = _freeze(monkeypatch, tmp_path)
    (exe_dir / "portable").write_text("")
    assert config._base_dir() == exe_dir.resolve()


def test_base_dir_is_project_root_when_not_frozen(monkeypatch):
    import sys
    from pathlib import Path

    from invoice_reader import config

    monkeypatch.delattr(sys, "frozen", raising=False)
    assert config._base_dir() == Path(config.__file__).resolve().parent.parent
