"""The processing pipeline shared by the desktop app and the command line."""

import shutil
import threading
import time
from datetime import datetime

from . import config, excel
from .extractor import extract, make_client
from .i18n import t
from .validator import describe, duplicate_key, validate


def write_log(line: str) -> str:
    stamped = f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {line}"
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    with config.LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(stamped + "\n")
    return stamped


def run(settings: dict, log=print, progress=None, stop: threading.Event = None,
        client=None, extract_fn=extract) -> dict:
    """Process every invoice in the input folder.

    log(line, kind) receives each log line (kind: info / ok / review / error).
    progress(done, total) is called after each invoice. Setting `stop` ends the run
    after the current invoice. `client` and `extract_fn` can be replaced in tests.
    """
    def emit(text, kind="info"):
        log(write_log(text), kind)

    config.ensure_dirs()
    files = config.pending_files()
    result = {"ok": 0, "review": 0, "failed": 0, "total": len(files), "stopped": False}
    if not files:
        emit(t("log_none"))
        return result

    provider = settings.get("provider", "gemini")
    model = config.model_name(settings, provider)
    if client is None:
        client = make_client(provider, config.api_key(settings, provider))
    delay = float(settings.get("delay", 7)) if provider == "gemini" else 0

    wb = excel.open_workbook(config.EXCEL_PATH)
    keys = excel.existing_keys(wb) | excel.load_seen(config.SEEN_PATH)
    emit(t("log_start", n=len(files), p=provider, m=model))

    for i, path in enumerate(files, start=1):
        if stop is not None and stop.is_set():
            result["stopped"] = True
            emit(t("log_stopped"))
            break

        def on_retry(attempt, error, wait, name=path.name):
            emit(t("log_retry", a=attempt, f=name, e=error, w=wait), "error")

        try:
            data = extract_fn(path, client, provider, model, on_retry=on_retry)
        except Exception as e:  # noqa: BLE001 - file stays in the input folder for another try
            result["failed"] += 1
            emit(t("log_error", f=path.name, e=e), "error")
        else:
            problems = validate(data, keys)
            reason = describe(problems)
            excel.write_row(wb, data, path.name, reason)
            wb.save(config.EXCEL_PATH)  # save after every invoice so nothing is lost
            if problems:
                result["review"] += 1
                shutil.move(str(path), config.REVIEW_DIR / path.name)
                emit(t("log_review", f=path.name, r=reason), "review")
            else:
                result["ok"] += 1
                key = duplicate_key(data)
                if key:
                    keys.add(key)
                    excel.save_seen(config.SEEN_PATH, keys)
                shutil.move(str(path), config.DONE_DIR / path.name)
                emit(t("log_ok", f=path.name, s=data.get("supplier_name"),
                       t=data.get("total_amount")), "ok")

        if progress:
            progress(i, len(files))
        if delay and i < len(files) and not (stop is not None and stop.is_set()):
            time.sleep(delay)  # free-tier rate limit

    emit(t("log_done", ok=result["ok"], rv=result["review"], fl=result["failed"]))
    return result
