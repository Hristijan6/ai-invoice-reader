"""Macedonian / English interface strings."""

LANGUAGES = {"mk": "Македонски", "en": "English"}
_current = "mk"

STRINGS = {
    # Header and navigation
    "tagline": {"mk": "Брзо. Точно. Паметно.", "en": "Fast. Accurate. Smart."},
    "banner_sub": {"mk": "Читај, провери и извези фактури со вештачка интелигенција",
                   "en": "Read, validate and export invoices with artificial intelligence"},
    "nav_home": {"mk": "Почетна", "en": "Home"},
    "nav_settings": {"mk": "Поставки", "en": "Settings"},
    "nav_about": {"mk": "За апликацијата", "en": "About"},
    "nav_help": {"mk": "Помош", "en": "Help"},
    "status_ready": {"mk": "Подготвена", "en": "Ready"},
    "status_running": {"mk": "Обработува...", "en": "Processing..."},

    # Connection card
    "card_connection": {"mk": "AI конекција", "en": "AI connection"},
    "provider": {"mk": "AI провајдер:", "en": "AI provider:"},
    "provider_gemini": {"mk": "Google Gemini (бесплатно)", "en": "Google Gemini (free tier)"},
    "provider_claude": {"mk": "Claude (платено)", "en": "Claude (paid)"},
    "api_key": {"mk": "API клуч:", "en": "API key:"},
    "show": {"mk": "Прикажи", "en": "Show"},
    "save_key": {"mk": "Зачувај клуч", "en": "Save key"},
    "key_saved_secure": {"mk": "Клучот е зачуван безбедно (Windows Credential Manager).",
                         "en": "Key saved securely (Windows Credential Manager)."},
    "key_saved_file": {"mk": "Клучот е зачуван во config.json (нема безбедно складиште на системот).",
                       "en": "Key saved in config.json (no secure store on this system)."},
    "key_store_secure": {"mk": "Клучот се чува безбедно во Windows Credential Manager, не во датотека.",
                         "en": "The key is stored securely in Windows Credential Manager, not in a file."},
    "key_store_file": {"mk": "Нема безбедно складиште: клучот се чува во config.json. Не ја споделувај таа датотека.",
                       "en": "No secure store available: the key is kept in config.json. Don't share that file."},
    "get_key": {"mk": "Каде да земам клуч?", "en": "Where do I get a key?"},

    # Actions
    "add": {"mk": "Додади фактури", "en": "Add invoices"},
    "add_sub": {"mk": "PDF, JPG, PNG", "en": "PDF, JPG, PNG"},
    "input_folder": {"mk": "Влезна папка", "en": "Input folder"},
    "input_folder_sub": {"mk": "Отвори папка", "en": "Open folder"},
    "process": {"mk": "Обработи фактури", "en": "Process invoices"},
    "process_sub": {"mk": "Започни анализа", "en": "Start analysis"},
    "stop": {"mk": "Стоп", "en": "Stop"},
    "stop_sub": {"mk": "По тековната фактура", "en": "After current invoice"},
    "excel": {"mk": "Отвори Excel", "en": "Open Excel"},
    "excel_sub": {"mk": "Резултати", "en": "Results"},
    "new_excel": {"mk": "🗂  Нов Excel", "en": "🗂  New Excel"},
    "new_excel_confirm": {
        "mk": "Сегашниот Excel ќе се премести во папката data\\archive, а следната обработка ќе започне нов, празен Excel.\n\n"
              "Веќе обработените фактури и понатаму ќе се препознаваат како дупликати.\n\nПродолжи?",
        "en": "The current Excel file will be moved to data\\archive and the next run will start a new, empty one.\n\n"
              "Invoices that were already processed will still be detected as duplicates.\n\nContinue?"},
    "new_excel_none": {"mk": "Сè уште нема Excel. Ќе се направи при првата обработка.",
                       "en": "There is no Excel file yet. It is created on the first run."},
    "new_excel_running": {"mk": "Почекај да заврши обработката.", "en": "Wait until processing has finished."},
    "new_excel_locked": {"mk": "Excel-от е отворен во друга програма. Затвори го и пробај пак.",
                         "en": "The Excel file is open in another program. Close it and try again."},
    "new_excel_done": {"mk": "Стариот Excel е архивиран како {f}. Следната обработка почнува нов Excel.",
                       "en": "Old Excel archived as {f}. The next run starts a new Excel file."},
    "new_excel_done_open": {"mk": "Стариот Excel е зачуван како {f} во data\\archive.\n\nДа ја отворам папката?",
                            "en": "The old Excel file was saved as {f} in data\\archive.\n\nOpen the folder?"},
    "test_invoices": {"mk": "Тест фактури", "en": "Test invoices"},
    "review_folder": {"mk": "За проверка", "en": "Needs review"},
    "done_folder": {"mk": "Обработени", "en": "Processed"},
    "test_text": {"mk": "Направи измислени фактури за да ја пробаш апликацијата без вистински податоци. "
                        "Околу 20% имаат намерна грешка, за да видиш како работи проверката.",
                  "en": "Create fictional invoices to try the app without real data. About 20% contain "
                        "a deliberate error, so you can see the validation at work."},
    "test_button": {"mk": "Направи тест фактури", "en": "Create test invoices"},
    "test_prompt": {"mk": "Колку измислени фактури да направам? (1-500)",
                    "en": "How many fake invoices should I create? (1-500)"},
    "test_made": {"mk": "Направени {n} тест фактури ({e} со намерна грешка).",
                  "en": "Created {n} test invoices ({e} with a deliberate error)."},
    "added": {"mk": "Додадени {n} фактури.", "en": "Added {n} invoices."},
    "pick_files": {"mk": "Избери фактури", "en": "Choose invoices"},

    # Progress
    "waiting": {"mk": "Фактури што чекаат: {n}", "en": "Invoices waiting: {n}"},
    "idle": {"mk": "Додади фактури и кликни „Обработи“.", "en": "Add invoices and click “Process”."},
    "working": {"mk": "Обработувам {d} од {t}...", "en": "Processing {d} of {t}..."},
    "finished": {"mk": "Обработката е завршена.", "en": "Processing finished."},
    "finished_errors": {"mk": "Завршено. Неуспешните чекаат нов обид.",
                        "en": "Finished. Failed ones are waiting for a retry."},
    "stat_ok": {"mk": "Точни", "en": "Valid"},
    "stat_review": {"mk": "За проверка", "en": "Review"},
    "stat_failed": {"mk": "Грешки", "en": "Errors"},
    "log": {"mk": "Лог", "en": "Log"},
    "clear_log": {"mk": "Исчисти", "en": "Clear"},

    # Processing log
    "log_start": {"mk": "Почнувам: {n} фактури, {p} / {m}", "en": "Starting: {n} invoices, {p} / {m}"},
    "log_none": {"mk": "Нема фактури во влезната папка.", "en": "No invoices in the input folder."},
    "log_ok": {"mk": "OK      {f}: {s} | {t}", "en": "OK      {f}: {s} | {t}"},
    "log_review": {"mk": "ПРОВЕРИ {f}: {r}", "en": "REVIEW  {f}: {r}"},
    "log_error": {"mk": "ГРЕШКА  {f}: {e}", "en": "ERROR   {f}: {e}"},
    "log_retry": {"mk": "обид {a} за {f} не успеа ({e}), чекам {w} сек...",
                  "en": "attempt {a} for {f} failed ({e}), waiting {w}s..."},
    "log_done": {"mk": "Готово: {ok} точни, {rv} за проверка, {fl} грешки",
                 "en": "Done: {ok} valid, {rv} for review, {fl} errors"},
    "log_stopped": {"mk": "Запрено од корисникот.", "en": "Stopped by user."},

    # Validation problems
    "p_missing": {"mk": "Недостасува: {field}", "en": "Missing: {field}"},
    "p_bad_date": {"mk": "Неважечки датум: {value}", "en": "Invalid date: {value}"},
    "p_future_date": {"mk": "Датумот е во иднина", "en": "Date is in the future"},
    "p_sum": {"mk": "Збирот не се совпаѓа: {net} + {vat} ≠ {total}",
              "en": "Totals don't match: {net} + {vat} ≠ {total}"},
    "p_duplicate": {"mk": "Дупликат: фактурата веќе е внесена", "en": "Duplicate: invoice already recorded"},

    # Excel columns and sheets
    "col_supplier_name": {"mk": "Добавувач", "en": "Supplier"},
    "col_supplier_tax_id": {"mk": "ЕДБ", "en": "Tax ID"},
    "col_invoice_number": {"mk": "Број на фактура", "en": "Invoice number"},
    "col_invoice_date": {"mk": "Датум", "en": "Date"},
    "col_currency": {"mk": "Валута", "en": "Currency"},
    "col_net_amount": {"mk": "Износ без ДДВ", "en": "Net amount"},
    "col_vat_amount": {"mk": "ДДВ", "en": "VAT"},
    "col_total_amount": {"mk": "Вкупно", "en": "Total"},
    "col_file": {"mk": "Датотека", "en": "File"},
    "col_processed": {"mk": "Обработено", "en": "Processed"},
    "col_reason": {"mk": "Причина", "en": "Reason"},
    "sheet_ok": {"mk": "Фактури", "en": "Invoices"},
    "sheet_review": {"mk": "За проверка", "en": "Needs review"},

    # Settings page
    "settings_title": {"mk": "Поставки", "en": "Settings"},
    "appearance": {"mk": "Изглед", "en": "Appearance"},
    "language": {"mk": "Јазик", "en": "Language"},
    "theme": {"mk": "Тема", "en": "Theme"},
    "theme_dark": {"mk": "Темна", "en": "Dark"},
    "theme_light": {"mk": "Светла", "en": "Light"},
    "model": {"mk": "Модел (празно = стандарден)", "en": "Model (empty = default)"},
    "delay": {"mk": "Пауза меѓу фактури (секунди)", "en": "Pause between invoices (seconds)"},
    "delay_hint": {"mk": "Бесплатниот Gemini има лимит на барања во минута.",
                   "en": "The free Gemini tier limits requests per minute."},
    "data_folder": {"mk": "Папка со податоци", "en": "Data folder"},
    "open": {"mk": "Отвори", "en": "Open"},
    "save": {"mk": "Зачувај", "en": "Save"},
    "saved": {"mk": "Зачувано.", "en": "Saved."},
    "privacy_title": {"mk": "Приватност", "en": "Privacy"},
    "privacy_text": {
        "mk": "На бесплатното ниво Google може да ги користи податоците за подобрување на своите "
              "производи. Користи го само за тест фактури. За вистински фактури од клиенти користи "
              "платен API (Gemini или Claude).",
        "en": "On the free tier Google may use your data to improve its products. Use it only for "
              "test invoices. For real client invoices, use a paid API (Gemini or Claude)."},

    # About page
    "about_text": {
        "mk": "AI Invoice Reader ги чита PDF фактурите и сликите од фактури со вештачка интелигенција, "
              "ги вади клучните податоци, ги проверува и ги запишува во Excel.\n\n"
              "Рачното внесување што трае 3-5 минути по фактура сега трае неколку секунди.",
        "en": "AI Invoice Reader reads PDF invoices and invoice photos with artificial intelligence, "
              "extracts the key fields, validates them and writes them to Excel.\n\n"
              "Manual data entry that takes 3-5 minutes per invoice now takes seconds."},
    "features": {"mk": "Можности", "en": "Features"},
    "feature_list": {
        "mk": "• PDF, JPG и PNG фактури, со различен изглед и јазик\n"
              "• Проверка на збир, датум и задолжителни полиња\n"
              "• Откривање дупликати\n"
              "• Сомнителните фактури одат во посебна папка и лист\n"
              "• Автоматски повторни обиди при пад на мрежа или сервис\n"
              "• Google Gemini (бесплатно) или Claude",
        "en": "• PDF, JPG and PNG invoices, in any layout or language\n"
              "• Checks totals, dates and required fields\n"
              "• Duplicate detection\n"
              "• Suspicious invoices go to a separate folder and sheet\n"
              "• Automatic retries on network or service errors\n"
              "• Google Gemini (free tier) or Claude"},
    "version": {"mk": "Верзија", "en": "Version"},
    "license": {"mk": "Лиценца: MIT", "en": "License: MIT"},

    # Help page
    "help_steps_title": {"mk": "Како се користи", "en": "How to use"},
    "help_steps": {
        "mk": "1. Земи бесплатен API клуч на aistudio.google.com („Get API key“).\n"
              "2. Во „Поставки“ залепи го клучот и кликни „Зачувај клуч“.\n"
              "3. Кликни „Додади фактури“ (или направи тест фактури подолу).\n"
              "4. Кликни „Обработи фактури“ и следи го логот.\n"
              "5. Кликни „Отвори Excel“. Точните се во првиот лист, сомнителните во „За проверка“.\n"
              "   Клик на бројачите („Точни“, „За проверка“, „Грешки“) ја отвора соодветната папка.",
        "en": "1. Get a free API key at aistudio.google.com (“Get API key”).\n"
              "2. In “Settings”, paste the key and click “Save key”.\n"
              "3. Click “Add invoices” (or create test invoices below).\n"
              "4. Click “Process invoices” and watch the log.\n"
              "5. Click “Open Excel”. Valid invoices are on the first sheet, flagged ones on “Needs review”.\n"
              "   Click a counter (“Valid”, “Review”, “Errors”) to open its folder."},
    "help_trouble_title": {"mk": "Чести проблеми", "en": "Troubleshooting"},
    "help_trouble": {
        "mk": "• 503 UNAVAILABLE: сервисот е преоптоварен. Апликацијата сама пробува пак.\n"
              "• 429 / квота: надминат е бесплатниот лимит. Зголеми ја паузата или почекај.\n"
              "• getaddrinfo failed: нема интернет. Неуспешните фактури остануваат за нов обид.\n"
              "• Модел не постои: во Поставки внеси друг модел (види aistudio.google.com).",
        "en": "• 503 UNAVAILABLE: the service is overloaded. The app retries automatically.\n"
              "• 429 / quota: free limit reached. Increase the pause or wait.\n"
              "• getaddrinfo failed: no internet. Failed invoices stay for another try.\n"
              "• Model not found: set another model in Settings (see aistudio.google.com)."},

    # Right-click menu
    "menu_cut": {"mk": "Исечи", "en": "Cut"},
    "menu_copy": {"mk": "Копирај", "en": "Copy"},
    "menu_paste": {"mk": "Залепи", "en": "Paste"},
    "menu_select_all": {"mk": "Избери сè", "en": "Select all"},

    # Errors
    "no_key": {"mk": "Внеси API клуч во Поставки и кликни „Зачувај клуч“.",
               "en": "Enter an API key in Settings and click “Save key”."},
    "no_key_notice": {"mk": "Нема API клуч. Кликни тука за да го внесеш во Поставки.",
                      "en": "No API key yet. Click here to add it in Settings."},
    "error": {"mk": "Грешка", "en": "Error"},
    "missing_file": {"mk": "{f} сè уште не постои.", "en": "{f} doesn't exist yet."},
}


def set_language(lang: str) -> None:
    global _current
    _current = lang if lang in LANGUAGES else "mk"


def language() -> str:
    return _current


def t(key: str, **params) -> str:
    text = STRINGS.get(key, {}).get(_current) or STRINGS.get(key, {}).get("en") or key
    return text.format(**params) if params else text
