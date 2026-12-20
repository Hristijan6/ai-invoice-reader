"""Command line: python -m invoice_reader [--provider gemini|claude] [--lang mk|en]"""

import argparse

from . import config
from .i18n import set_language
from .processor import run


def main() -> None:
    parser = argparse.ArgumentParser(description="Process invoices in data/input with AI.")
    parser.add_argument("--provider", choices=config.PROVIDERS)
    parser.add_argument("--model")
    parser.add_argument("--lang", choices=("mk", "en"))
    args = parser.parse_args()

    settings = config.load_settings()
    config.migrate_keys(settings)
    if args.provider:
        settings["provider"] = args.provider
    if args.model:
        settings["model"] = args.model
    set_language(args.lang or settings.get("language", "mk"))

    try:
        run(settings, log=lambda line, kind: print(line))
    except RuntimeError as e:
        raise SystemExit(f"Error: {e}. Save a key in the app (app.pyw) or set "
                         f"{config.KEY_ENV[settings['provider']]}.")
    print(f"\nExcel: {config.EXCEL_PATH}")


if __name__ == "__main__":
    main()
