"""Modern desktop interface (CustomTkinter)."""

import os
import queue
import shutil
import subprocess
import sys
import threading
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFont, ImageTk

from . import __version__, config, excel, processor
from .i18n import LANGUAGES, set_language, t

# ---------------------------------------------------------------- colours (light, dark)
BG = ("#F2F4FB", "#0A0F24")
SIDEBAR = ("#FFFFFF", "#0F1631")
CARD = ("#FFFFFF", "#131B3A")
CARD_HOVER = ("#EEF0FA", "#1A2450")
BORDER = ("#DCE1F0", "#242E5C")
TEXT = ("#161B36", "#E9EBF8")
MUTED = ("#5E6688", "#8D95BC")
ACCENT = ("#6A45F5", "#6E4BFF")
ACCENT_HOVER = ("#5733E0", "#5A37F0")
STOP = ("#DC2626", "#E04848")
STOP_HOVER = ("#B91C1C", "#C43636")
GREEN, YELLOW, RED = "#22C55E", "#F5B83D", "#EF4444"
LOG_BG = ("#151B36", "#0B1029")
LOG_COLORS = {"info": "#8FB8FF", "ok": "#4ADE80", "review": "#FACC15", "error": "#F87171"}

IS_WINDOWS = sys.platform.startswith("win")
FAMILY = "Segoe UI" if IS_WINDOWS else "DejaVu Sans"
MONO = "Consolas" if IS_WINDOWS else "DejaVu Sans Mono"
BANNER_H = 108
# Physical key codes for C, V, X, A. With a Cyrillic (e.g. Macedonian) keyboard layout Tk receives
# the Cyrillic letter instead of "v", so Ctrl+V etc. don't work unless we match the physical key.
CLIP_KEYCODES = (
    {67: "copy", 86: "paste", 88: "cut", 65: "select_all"} if IS_WINDOWS
    else {54: "copy", 55: "paste", 53: "cut", 38: "select_all"} if sys.platform.startswith("linux")
    else {8: "copy", 9: "paste", 7: "cut", 0: "select_all"}  # macOS
)
KEY_URLS = {"gemini": "https://aistudio.google.com/apikey",
            "claude": "https://console.anthropic.com/settings/keys"}


def font(size=13, weight="normal"):
    return ctk.CTkFont(family=FAMILY, size=size, weight=weight)


def _pil_font(size, bold=False):
    candidates = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"] if bold
        else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    ) + [f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf"]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def open_path(path: Path) -> None:
    if path.suffix == "":
        path.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        messagebox.showinfo("AI Invoice Reader", t("missing_file", f=path.name))
        return
    if IS_WINDOWS:
        os.startfile(path)  # noqa: S606 - opens the folder/file with the default app
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(path)])


# ---------------------------------------------------------------- generated artwork
def _gradient(size, stops):
    """Horizontal gradient through a list of RGB stops."""
    w, h = size
    img = Image.new("RGB", size)
    px = img.load()
    for x in range(w):
        pos = x / max(w - 1, 1) * (len(stops) - 1)
        i = min(int(pos), len(stops) - 2)
        f = pos - i
        c = tuple(int(stops[i][k] + (stops[i + 1][k] - stops[i][k]) * f) for k in range(3))
        for y in range(h):
            px[x, y] = c
    return img


def _document_icon(draw, x, y, s):
    """A document with a sparkle badge, drawn at (x, y) with size s."""
    w, h = s * 0.62, s * 0.8
    fold = s * 0.18
    pts = [(x, y), (x + w - fold, y), (x + w, y + fold), (x + w, y + h), (x, y + h)]
    draw.polygon(pts, fill=(240, 244, 255))
    draw.polygon([(x + w - fold, y), (x + w - fold, y + fold), (x + w, y + fold)], fill=(190, 200, 245))
    for i, frac in enumerate((0.55, 0.75, 0.75, 0.45)):
        ly = y + h * (0.3 + i * 0.15)
        draw.rounded_rectangle([x + w * 0.15, ly, x + w * (0.15 + frac * 0.7), ly + s * 0.035],
                               radius=s * 0.02, fill=(110, 90, 230))
    cx, cy, r = x + w * 0.95, y + h * 0.85, s * 0.2
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(40, 120, 255))
    k = r * 0.55
    draw.polygon([(cx, cy - k), (cx + k * 0.28, cy - k * 0.28), (cx + k, cy), (cx + k * 0.28, cy + k * 0.28),
                  (cx, cy + k), (cx - k * 0.28, cy + k * 0.28), (cx - k, cy), (cx - k * 0.28, cy - k * 0.28)],
                 fill="white")


def make_logo(size=128) -> Image.Image:
    img = _gradient((size, size), [(124, 77, 255), (59, 91, 255)]).convert("RGBA")
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=size * 0.26, fill=255)
    img.putalpha(mask)
    _document_icon(ImageDraw.Draw(img), size * 0.2, size * 0.13, size * 0.78)
    return img


def make_banner(width, height, title, subtitle) -> Image.Image:
    scale = 2  # draw at 2x for crisp text on high-DPI screens
    w, h = width * scale, height * scale
    img = _gradient((w, h), [(28, 20, 92), (62, 33, 190), (40, 70, 235), (24, 120, 255)]).convert("RGBA")
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for i, alpha in enumerate((50, 35, 22)):
        off = i * h * 0.22
        gd.ellipse([w * 0.55 + off, h * 0.35 - off * 0.3, w * 1.5 + off, h * 2.3], outline=(140, 200, 255, alpha),
                   width=int(h * 0.05))
    img = Image.alpha_composite(img, glow)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=18 * scale, fill=255)
    img.putalpha(mask)
    d = ImageDraw.Draw(img)
    icon = h * 0.62
    _document_icon(d, h * 0.32, h * 0.18, icon)
    tx = h * 0.32 + icon * 1.05
    d.text((tx, h * 0.2), title, font=_pil_font(int(h * 0.27), bold=True), fill="white")
    d.text((tx, h * 0.58), subtitle, font=_pil_font(int(h * 0.14)), fill=(205, 214, 255))
    return img


# ---------------------------------------------------------------- widgets
class Tile(ctk.CTkFrame):
    """A large clickable card with an icon, a title and a subtitle."""

    def __init__(self, master, icon, title, subtitle, command, primary=False):
        self.normal = ACCENT if primary else CARD
        self.hover = ACCENT_HOVER if primary else CARD_HOVER
        super().__init__(master, fg_color=self.normal, corner_radius=14, border_width=0 if primary else 1,
                         border_color=BORDER, height=68, cursor="hand2")
        self.command, self.primary, self.enabled = command, primary, True
        txt = "white" if primary else TEXT
        sub = "#DCD6FF" if primary else MUTED
        self.icon = ctk.CTkLabel(self, text=icon, font=font(24), text_color=txt, width=32)
        self.icon.grid(row=0, column=0, rowspan=2, padx=(14, 8), pady=10)
        self.title = ctk.CTkLabel(self, text=title, font=font(15 if primary else 13, "bold"), text_color=txt,
                                  anchor="w")
        self.title.grid(row=0, column=1, sticky="sw", padx=(0, 10), pady=(12, 0))
        self.sub = ctk.CTkLabel(self, text=subtitle, font=font(12), text_color=sub, anchor="w")
        self.sub.grid(row=1, column=1, sticky="nw", padx=(0, 10), pady=(0, 10))
        self.grid_columnconfigure(1, weight=1)
        for widget in (self, self.icon, self.title, self.sub):
            widget.bind("<Button-1>", self._click)
            widget.bind("<Enter>", lambda e: self.configure(fg_color=self.hover))
            widget.bind("<Leave>", lambda e: self.configure(fg_color=self.normal))

    def _click(self, _event):
        if self.enabled:
            self.command()

    def set(self, icon=None, title=None, subtitle=None, normal=None, hover=None):
        if icon:
            self.icon.configure(text=icon)
        if title:
            self.title.configure(text=title)
        if subtitle:
            self.sub.configure(text=subtitle)
        if normal:
            self.normal, self.hover = normal, hover
            self.configure(fg_color=normal)


class Ring(ctk.CTkCanvas):
    """Circular progress indicator."""

    def __init__(self, master, size=96):
        super().__init__(master, width=size, height=size, highlightthickness=0)
        self.size, self.value, self.done = size, 0.0, False

    def draw(self, value=None, done=None):
        if value is not None:
            self.value = value
        if done is not None:
            self.done = done
        dark = ctk.get_appearance_mode() == "Dark"
        bg = CARD[1] if dark else CARD[0]
        self.configure(bg=bg)
        self.delete("all")
        s, pad, width = self.size, 10, 10
        self.create_oval(pad, pad, s - pad, s - pad, outline="#26305C" if dark else "#E3E7F3", width=width)
        if self.value > 0:
            extent = -359.9 * min(self.value, 1.0)
            self.create_arc(pad, pad, s - pad, s - pad, start=90, extent=extent, style="arc",
                            outline=GREEN, width=width)
        self.create_text(s / 2, s / 2, text=f"{int(self.value * 100)}%", fill="#E9EBF8" if dark else "#161B36",
                         font=(FAMILY, 15, "bold"))


def card(master, **kw):
    return ctk.CTkFrame(master, fg_color=CARD, corner_radius=16, border_width=1, border_color=BORDER, **kw)


def heading(master, icon, text):
    return ctk.CTkLabel(master, text=f"{icon}  {text}", font=font(16, "bold"), text_color=TEXT, anchor="w")


# ---------------------------------------------------------------- application
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.settings = config.load_settings()
        config.migrate_keys(self.settings)
        set_language(self.settings.get("language", "mk"))
        ctk.set_appearance_mode(self.settings.get("theme", "dark"))
        config.ensure_dirs()

        self.title("AI Invoice Reader")
        self._fit_window()
        self.configure(fg_color=BG)
        self._logo = make_logo(256)
        self._icon_photo = ImageTk.PhotoImage(self._logo.resize((64, 64)))
        self.iconphoto(True, self._icon_photo)

        self.messages = queue.Queue()
        self.stop_event = threading.Event()
        self.running = False
        self.page = "home"
        self.log_lines = []  # (line, kind), kept when the UI is rebuilt
        self.stats = {"ok": 0, "review": 0, "failed": 0}
        self.progress_value, self.status_key = 0.0, ("idle", {})

        self.build()
        self._setup_clipboard()
        self.after(100, self.poll)

    # ------------------------------------------------------------ clipboard (works with any keyboard layout)
    def _setup_clipboard(self):
        for widget_class in ("Entry", "Text"):
            self.bind_class(widget_class, "<Control-KeyPress>", self._ctrl_key, add="+")
            self.bind_class(widget_class, "<Button-3>", self._context_menu, add="+")

    def _ctrl_key(self, event):
        action = CLIP_KEYCODES.get(event.keycode)
        if not action or event.keysym.lower() in ("c", "v", "x", "a"):
            return None  # Latin layout: Tk already handles it
        self._clipboard_action(event.widget, action)
        return "break"

    def _clipboard_action(self, widget, action):
        if action == "select_all":
            if isinstance(widget, tk.Entry):
                widget.select_range(0, "end")
                widget.icursor("end")
            else:
                widget.tag_add("sel", "1.0", "end")
        else:
            widget.event_generate(f"<<{action.capitalize()}>>")

    def _context_menu(self, event):
        widget = event.widget
        widget.focus_set()
        menu = tk.Menu(self, tearoff=0)
        for action, key in (("cut", "menu_cut"), ("copy", "menu_copy"), ("paste", "menu_paste"),
                            ("select_all", "menu_select_all")):
            if action == "select_all":
                menu.add_separator()
            menu.add_command(label=t(key), command=lambda a=action: self._clipboard_action(widget, a))
        menu.tk_popup(event.x_root, event.y_root)

    def _fit_window(self):
        """Use 1200x860, but never more than ~92% of the screen (also at 125-150% Windows scaling)."""
        scaling = ctk.ScalingTracker.get_window_scaling(self)
        screen_w = self.winfo_screenwidth() / scaling
        screen_h = self.winfo_screenheight() / scaling
        w, h = min(1200, int(screen_w * 0.94)), min(860, int(screen_h * 0.9))
        self.geometry(f"{w}x{h}+{int((screen_w - w) / 2)}+{max(int((screen_h - h) / 3), 0)}")
        self.minsize(min(1000, w), min(700, h))
        if h < 780 and IS_WINDOWS:
            self.after(200, lambda: self.state("zoomed"))

    # ------------------------------------------------------------ layout
    def build(self):
        typed_key = self.key_entry.get() if getattr(self, "key_entry", None) and self.key_entry.winfo_exists() else None
        self._typed_key = typed_key
        for child in self.winfo_children():
            child.destroy()
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.build_sidebar()

        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=0, column=1, sticky="nsew", padx=(0, 22), pady=18)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(1, weight=1)
        self.build_header(main)

        self.pages_frame = ctk.CTkFrame(main, fg_color="transparent")
        self.pages_frame.grid(row=1, column=0, sticky="nsew", pady=(14, 0))
        self.pages_frame.grid_columnconfigure(0, weight=1)
        self.pages_frame.grid_rowconfigure(0, weight=1)
        self.pages = {
            "home": self.build_home(self.pages_frame),
            "settings": self.build_settings(self.pages_frame),
            "about": self.build_about(self.pages_frame),
            "help": self.build_help(self.pages_frame),
        }
        self.show(self.page)
        self.refresh_counts()

    def build_sidebar(self):
        side = ctk.CTkFrame(self, fg_color=SIDEBAR, corner_radius=20, width=220, border_width=1,
                            border_color=BORDER)
        side.grid(row=0, column=0, sticky="nsw", padx=18, pady=18)
        side.grid_propagate(False)
        side.grid_columnconfigure(0, weight=1)
        side.grid_rowconfigure(6, weight=1)

        logo = ctk.CTkImage(self._logo, self._logo, size=(64, 64))
        ctk.CTkLabel(side, image=logo, text="").grid(row=0, column=0, pady=(26, 24))

        self.nav = {}
        for row, (key, icon) in enumerate(
                [("home", "🏠"), ("settings", "⚙"), ("about", "ⓘ"), ("help", "?")], start=1):
            btn = ctk.CTkButton(side, text=f"  {icon}    {t('nav_' + key)}", anchor="w", height=46,
                                corner_radius=12, font=font(14), fg_color="transparent", text_color=TEXT,
                                hover_color=CARD_HOVER, command=lambda k=key: self.show(k))
            btn.grid(row=row, column=0, sticky="ew", padx=14, pady=4)
            self.nav[key] = btn

        status = ctk.CTkFrame(side, fg_color=CARD_HOVER, corner_radius=12)
        status.grid(row=7, column=0, sticky="ew", padx=14, pady=18)
        status.grid_columnconfigure(1, weight=1)
        self.status_dot = ctk.CTkLabel(status, text="●", font=font(16), text_color=GREEN)
        self.status_dot.grid(row=0, column=0, padx=(14, 6), pady=(10, 0))
        self.status_label = ctk.CTkLabel(status, text="", font=font(13, "bold"), text_color=TEXT, anchor="w")
        self.status_label.grid(row=0, column=1, columnspan=2, sticky="w", pady=(10, 0))
        ctk.CTkLabel(status, text=f"v{__version__}", font=font(12), text_color=MUTED).grid(
            row=1, column=0, columnspan=2, sticky="w", padx=14, pady=(2, 10))
        other = "en" if self.settings.get("language", "mk") == "mk" else "mk"
        self.lang_switch = ctk.CTkButton(status, text=f"🌐 {other.upper()}", width=62, height=26,
                                         font=font(12, "bold"), fg_color=SIDEBAR, hover_color=BORDER,
                                         text_color=TEXT, command=lambda: self.change_language(other))
        self.lang_switch.grid(row=1, column=2, padx=(4, 12), pady=(2, 10))
        if self.running:
            self.lang_switch.configure(state="disabled")
        self.set_running_status(self.running)

    def build_header(self, main):
        head = ctk.CTkFrame(main, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(head, text="AI Invoice Reader", font=font(28, "bold"), text_color=TEXT).grid(
            row=0, column=0, sticky="w")
        ctk.CTkLabel(head, text=t("tagline"), font=font(14), text_color=MUTED).grid(row=1, column=0, sticky="w")

    # ------------------------------------------------------------ home page
    def build_home(self, parent):
        page = ctk.CTkFrame(parent, fg_color="transparent")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(4, weight=1)

        # banner (regenerated to fit the width)
        self.banner = ctk.CTkLabel(page, text="", height=BANNER_H)
        self.banner.grid(row=0, column=0, sticky="ew")
        self._banner_width = 0
        self.banner.bind("<Configure>", self._resize_banner)

        # reminder when no API key is saved
        self.key_notice = ctk.CTkButton(page, text="", height=40, corner_radius=12, font=font(13, "bold"),
                                        fg_color=("#FFF4DB", "#3A2E10"), hover_color=("#FFEAC0", "#4A3B14"),
                                        text_color=("#8A5A00", "#F5C451"), anchor="w",
                                        command=lambda: self.show("settings"))
        self.refresh_key_notice()

        # main actions
        actions = ctk.CTkFrame(page, fg_color="transparent")
        actions.grid(row=2, column=0, sticky="ew", pady=(14, 0))
        actions.grid_columnconfigure((0, 2), weight=2, uniform="side")
        actions.grid_columnconfigure(1, weight=3)
        Tile(actions, "📄", t("add"), t("add_sub"), self.add_files).grid(row=0, column=0, sticky="ew", padx=(0, 7))
        self.process_tile = Tile(actions, "▶", t("process"), t("process_sub"), self.toggle_run, primary=True)
        self.process_tile.grid(row=0, column=1, sticky="ew", padx=7)
        if self.running:
            self.process_tile.set("■", t("stop"), t("stop_sub"), STOP, STOP_HOVER)
        Tile(actions, "📊", t("excel"), t("excel_sub"),
             lambda: open_path(config.EXCEL_PATH)).grid(row=0, column=2, sticky="ew", padx=(7, 0))
        ctk.CTkButton(actions, text=t("new_excel"), command=self.new_excel, height=28, width=0,
                      corner_radius=8, font=font(12), fg_color="transparent", hover_color=CARD_HOVER,
                      text_color=MUTED).grid(row=1, column=2, sticky="e", pady=(6, 0))

        # progress (the counters open their folders)
        prog = card(page)
        prog.grid(row=3, column=0, sticky="ew", pady=(14, 0))
        prog.grid_columnconfigure(1, weight=1)
        self.ring = Ring(prog)
        self.ring.grid(row=0, column=0, rowspan=3, padx=(16, 14), pady=10)
        self.waiting_label = ctk.CTkLabel(prog, text="", font=font(17, "bold"), text_color=TEXT, anchor="w",
                                          cursor="hand2")
        self.waiting_label.grid(row=0, column=1, sticky="sw", pady=(16, 6))
        self.waiting_label.bind("<Button-1>", lambda e: open_path(config.INPUT_DIR))
        self.bar = ctk.CTkProgressBar(prog, height=12, corner_radius=6, progress_color=GREEN,
                                      fg_color=("#E3E7F3", "#26305C"))
        self.bar.grid(row=1, column=1, sticky="ew")
        self.status_text = ctk.CTkLabel(prog, text="", font=font(13), text_color=MUTED, anchor="w")
        self.status_text.grid(row=2, column=1, sticky="nw", pady=(6, 12))

        stats = ctk.CTkFrame(prog, fg_color="transparent")
        stats.grid(row=0, column=2, rowspan=3, padx=16)
        self.stat_labels = {}
        folders = {"ok": config.DONE_DIR, "review": config.REVIEW_DIR, "failed": config.INPUT_DIR}
        for col, (key, icon, color) in enumerate((("ok", "✔", GREEN), ("review", "⚠", YELLOW),
                                                   ("failed", "✖", RED))):
            box = ctk.CTkFrame(stats, fg_color=CARD_HOVER, corner_radius=12, width=100, height=84, cursor="hand2")
            box.grid(row=0, column=col, padx=5)
            box.grid_propagate(False)
            box.grid_columnconfigure(0, weight=1)
            parts = [ctk.CTkLabel(box, text=icon, font=font(16, "bold"), text_color=color),
                     ctk.CTkLabel(box, text="0", font=font(19, "bold"), text_color=TEXT, height=24),
                     ctk.CTkLabel(box, text=t("stat_" + key) + "  ↗", font=font(11), text_color=MUTED)]
            for row, part in enumerate(parts):
                part.grid(row=row, pady=(6, 0) if row == 0 else 0)
            for widget in [box] + parts:
                widget.bind("<Button-1>", lambda e, f=folders[key]: open_path(f))
                widget.bind("<Enter>", lambda e, b=box: b.configure(fg_color=BORDER))
                widget.bind("<Leave>", lambda e, b=box: b.configure(fg_color=CARD_HOVER))
            self.stat_labels[key] = parts[1]

        # log
        log_card = card(page)
        log_card.grid(row=4, column=0, sticky="nsew", pady=(14, 0))
        log_card.grid_columnconfigure(0, weight=1)
        log_card.grid_rowconfigure(1, weight=1)
        heading(log_card, "☰", t("log")).grid(row=0, column=0, sticky="w", padx=20, pady=(12, 6))
        ctk.CTkButton(log_card, text=t("clear_log"), width=90, height=28, font=font(12), fg_color=CARD_HOVER,
                      hover_color=BORDER, text_color=TEXT, command=self.clear_log).grid(
            row=0, column=1, padx=16, pady=(12, 6))
        self.log_box = ctk.CTkTextbox(log_card, font=ctk.CTkFont(family=MONO, size=12), fg_color=LOG_BG,
                                      text_color="#C9D1F5", corner_radius=10, wrap="word", height=120)
        self.log_box.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=14, pady=(0, 14))
        for kind, color in LOG_COLORS.items():
            self.log_box.tag_config(kind, foreground=color)
        for line, kind in self.log_lines:
            self._insert_log(line, kind)
        self.log_box.configure(state="disabled")
        self.update_stats()
        return page

    def refresh_key_notice(self):
        provider = self.settings.get("provider", "gemini")
        if config.api_key(self.settings, provider):
            self.key_notice.grid_forget()
        else:
            self.key_notice.configure(text="   ⚠   " + t("no_key_notice"))
            self.key_notice.grid(row=1, column=0, sticky="ew", pady=(14, 0))

    def _resize_banner(self, event):
        if abs(event.width - self._banner_width) < 4:
            return
        self._banner_width = event.width
        if hasattr(self, "_banner_job"):
            self.after_cancel(self._banner_job)
        self._banner_job = self.after(60, self._draw_banner)

    def _draw_banner(self):
        if not self.banner.winfo_exists():
            return
        scaling = ctk.ScalingTracker.get_widget_scaling(self.banner)
        width = max(int(self._banner_width / scaling), 400)
        img = make_banner(width, BANNER_H, "AI Invoice Reader", t("banner_sub"))
        self._banner_img = ctk.CTkImage(img, img, size=(width, BANNER_H))
        self.banner.configure(image=self._banner_img)

    # ------------------------------------------------------------ other pages
    def build_settings(self, parent):
        page = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        page.grid_columnconfigure(0, weight=1)

        conn = card(page)
        conn.grid(row=0, column=0, sticky="ew")
        conn.grid_columnconfigure(1, weight=1)
        heading(conn, "🔑", t("card_connection")).grid(row=0, column=0, columnspan=2, sticky="w", padx=20,
                                                       pady=(16, 10))
        link = ctk.CTkLabel(conn, text=t("get_key") + "  ↗", font=font(12, "bold"), text_color=ACCENT,
                            cursor="hand2")
        link.grid(row=0, column=2, columnspan=2, sticky="e", padx=20, pady=(16, 10))
        link.bind("<Button-1>", lambda e: webbrowser.open(KEY_URLS[self.provider()]))

        self.provider_names = {t("provider_gemini"): "gemini", t("provider_claude"): "claude"}
        ctk.CTkLabel(conn, text=t("provider"), font=font(13), text_color=MUTED).grid(
            row=1, column=0, sticky="w", padx=20, pady=6)
        self.provider_menu = ctk.CTkOptionMenu(
            conn, values=list(self.provider_names), font=font(13), dropdown_font=font(13), height=36,
            width=260, fg_color=CARD_HOVER, button_color=ACCENT, button_hover_color=ACCENT_HOVER,
            text_color=TEXT, command=lambda _: self.load_key())
        current = self.settings.get("provider", "gemini")
        self.provider_menu.set(next(n for n, p in self.provider_names.items() if p == current))
        self.provider_menu.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=6)

        ctk.CTkLabel(conn, text=t("api_key"), font=font(13), text_color=MUTED).grid(
            row=2, column=0, sticky="w", padx=20, pady=(6, 4))
        self.key_entry = ctk.CTkEntry(conn, show="•", height=36, font=font(13), border_color=BORDER,
                                      fg_color=CARD_HOVER, text_color=TEXT)
        self.key_entry.grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=(6, 4))
        self.show_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(conn, text=t("show"), variable=self.show_var, font=font(13), text_color=TEXT,
                        fg_color=ACCENT, hover_color=ACCENT_HOVER, checkbox_width=20, checkbox_height=20,
                        command=lambda: self.key_entry.configure(show="" if self.show_var.get() else "•")
                        ).grid(row=2, column=2, padx=12, pady=(6, 4))
        ctk.CTkButton(conn, text="💾  " + t("save_key"), height=36, font=font(13, "bold"), fg_color=ACCENT,
                      hover_color=ACCENT_HOVER, command=self.save_key).grid(row=2, column=3, padx=(0, 20),
                                                                           pady=(6, 4))
        secure = config.secure_store_available()
        ctk.CTkLabel(conn, text=("🔒  " + t("key_store_secure")) if secure else ("⚠  " + t("key_store_file")),
                     font=font(12), text_color=GREEN if secure else YELLOW, anchor="w").grid(
            row=3, column=1, columnspan=3, sticky="w", padx=(10, 0), pady=(0, 16))
        self.load_key()

        look = card(page)
        look.grid(row=1, column=0, sticky="ew", pady=(14, 0))
        heading(look, "🎨", t("appearance")).grid(row=0, column=0, columnspan=2, sticky="w", padx=20,
                                                      pady=(16, 10))
        ctk.CTkLabel(look, text=t("language"), font=font(13), text_color=MUTED).grid(
            row=1, column=0, sticky="w", padx=20, pady=6)
        lang = ctk.CTkSegmentedButton(look, values=list(LANGUAGES.values()), font=font(13),
                                      selected_color=ACCENT, selected_hover_color=ACCENT_HOVER,
                                      command=lambda v: self.change_language(
                                          next(k for k, n in LANGUAGES.items() if n == v)))
        lang.set(LANGUAGES[self.settings.get("language", "mk")])
        lang.grid(row=1, column=1, sticky="w", pady=6)
        ctk.CTkLabel(look, text=t("theme"), font=font(13), text_color=MUTED).grid(
            row=2, column=0, sticky="w", padx=20, pady=(6, 18))
        theme = ctk.CTkSegmentedButton(look, values=[t("theme_dark"), t("theme_light")], font=font(13),
                                       selected_color=ACCENT, selected_hover_color=ACCENT_HOVER,
                                       command=lambda v: self.change_theme(
                                           "dark" if v == t("theme_dark") else "light"))
        theme.set(t("theme_light") if self.settings.get("theme") == "light" else t("theme_dark"))
        theme.grid(row=2, column=1, sticky="w", pady=(6, 18))

        ai = card(page)
        ai.grid(row=2, column=0, sticky="ew", pady=(14, 0))
        ai.grid_columnconfigure(1, weight=1)
        heading(ai, "🤖", "AI").grid(row=0, column=0, sticky="w", padx=20, pady=(16, 10))
        ctk.CTkLabel(ai, text=t("model"), font=font(13), text_color=MUTED).grid(
            row=1, column=0, sticky="w", padx=20, pady=6)
        self.model_entry = ctk.CTkEntry(ai, height=34, font=font(13), fg_color=CARD_HOVER, border_color=BORDER,
                                        text_color=TEXT,
                                        placeholder_text=config.DEFAULT_MODELS[self.settings.get("provider",
                                                                                                 "gemini")])
        if self.settings.get("model"):
            self.model_entry.insert(0, self.settings["model"])
        self.model_entry.grid(row=1, column=1, sticky="ew", padx=(10, 20), pady=6)
        ctk.CTkLabel(ai, text=t("delay"), font=font(13), text_color=MUTED).grid(
            row=2, column=0, sticky="w", padx=20, pady=6)
        self.delay_entry = ctk.CTkEntry(ai, height=34, width=90, font=font(13), fg_color=CARD_HOVER,
                                        border_color=BORDER, text_color=TEXT)
        self.delay_entry.insert(0, str(self.settings.get("delay", 7)))
        self.delay_entry.grid(row=2, column=1, sticky="w", padx=(10, 20), pady=6)
        ctk.CTkLabel(ai, text=t("delay_hint"), font=font(12), text_color=MUTED).grid(
            row=3, column=1, sticky="w", padx=10)
        ctk.CTkButton(ai, text=t("save"), width=120, height=34, font=font(13, "bold"), fg_color=ACCENT,
                      hover_color=ACCENT_HOVER, command=self.save_advanced).grid(
            row=4, column=1, sticky="w", padx=10, pady=(12, 18))

        data = card(page)
        data.grid(row=3, column=0, sticky="ew", pady=(14, 0))
        data.grid_columnconfigure(0, weight=1)
        heading(data, "📂", t("data_folder")).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 6))
        ctk.CTkLabel(data, text=str(config.DATA_DIR), font=font(12), text_color=MUTED, anchor="w").grid(
            row=1, column=0, sticky="w", padx=20, pady=(0, 18))
        ctk.CTkButton(data, text=t("open"), width=100, height=32, fg_color=CARD_HOVER, hover_color=BORDER,
                      text_color=TEXT, command=lambda: open_path(config.DATA_DIR)).grid(
            row=1, column=1, padx=20, pady=(0, 18))

        priv = card(page)
        priv.grid(row=4, column=0, sticky="ew", pady=(14, 0))
        priv.grid_columnconfigure(0, weight=1)
        heading(priv, "🔒", t("privacy_title")).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 6))
        ctk.CTkLabel(priv, text=t("privacy_text"), font=font(13), text_color=TEXT, justify="left",
                     wraplength=760, anchor="w").grid(row=1, column=0, sticky="w", padx=20, pady=(0, 18))
        return page

    def build_about(self, parent):
        page = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        page.grid_columnconfigure(0, weight=1)
        top = card(page)
        top.grid(row=0, column=0, sticky="ew")
        top.grid_columnconfigure(1, weight=1)
        logo = ctk.CTkImage(self._logo, self._logo, size=(96, 96))
        ctk.CTkLabel(top, image=logo, text="").grid(row=0, column=0, rowspan=2, padx=24, pady=24)
        ctk.CTkLabel(top, text="AI Invoice Reader", font=font(24, "bold"), text_color=TEXT).grid(
            row=0, column=1, sticky="sw", pady=(24, 0))
        ctk.CTkLabel(top, text=f"{t('version')} {__version__}  ·  {t('license')}", font=font(13),
                     text_color=MUTED).grid(row=1, column=1, sticky="nw")
        ctk.CTkLabel(top, text=t("about_text"), font=font(14), text_color=TEXT, justify="left", wraplength=780,
                     anchor="w").grid(row=2, column=0, columnspan=2, sticky="w", padx=24, pady=(0, 24))
        feat = card(page)
        feat.grid(row=1, column=0, sticky="ew", pady=(14, 0))
        heading(feat, "✨", t("features")).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 6))
        ctk.CTkLabel(feat, text=t("feature_list"), font=font(14), text_color=TEXT, justify="left",
                     anchor="w").grid(row=1, column=0, sticky="w", padx=24, pady=(0, 18))
        tech = card(page)
        tech.grid(row=2, column=0, sticky="ew", pady=(14, 0))
        heading(tech, "🛠", "Tech").grid(row=0, column=0, sticky="w", padx=20, pady=(16, 6))
        ctk.CTkLabel(tech, text="Python · CustomTkinter · Google Gemini API · Claude API · openpyxl · pytest",
                     font=font(13), text_color=MUTED).grid(row=1, column=0, sticky="w", padx=24, pady=(0, 18))
        return page

    def build_help(self, parent):
        page = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        page.grid_columnconfigure(0, weight=1)
        for row, (icon, title, body) in enumerate((("🚀", "help_steps_title", "help_steps"),
                                                    ("🩺", "help_trouble_title", "help_trouble"))):
            box = card(page)
            box.grid(row=row, column=0, sticky="ew", pady=(0 if row == 0 else 14, 0))
            heading(box, icon, t(title)).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 6))
            ctk.CTkLabel(box, text=t(body), font=font(14), text_color=TEXT, justify="left", wraplength=800,
                         anchor="w").grid(row=1, column=0, sticky="w", padx=24, pady=(0, 18))
        test = card(page)
        test.grid(row=2, column=0, sticky="ew", pady=(14, 0))
        test.grid_columnconfigure(0, weight=1)
        heading(test, "🧪", t("test_invoices")).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 6))
        ctk.CTkLabel(test, text=t("test_text"), font=font(14), text_color=TEXT, justify="left", wraplength=540,
                     anchor="w").grid(row=1, column=0, sticky="w", padx=24, pady=(0, 18))
        ctk.CTkButton(test, text="🧪  " + t("test_button"), height=38, font=font(13, "bold"), fg_color=ACCENT,
                      hover_color=ACCENT_HOVER, command=self.make_test).grid(row=0, column=1, rowspan=2,
                                                                            padx=20, pady=16)
        return page

    def show(self, name):
        self.page = name
        for key, frame in self.pages.items():
            if key == name:
                frame.grid(row=0, column=0, sticky="nsew")
            else:
                frame.grid_forget()
        for key, btn in self.nav.items():
            btn.configure(fg_color=ACCENT if key == name else "transparent",
                          text_color="white" if key == name else TEXT,
                          hover_color=ACCENT_HOVER if key == name else CARD_HOVER)

    # ------------------------------------------------------------ settings actions
    def provider(self):
        return self.provider_names[self.provider_menu.get()]

    def load_key(self):
        self.key_entry.delete(0, "end")
        typed, self._typed_key = getattr(self, "_typed_key", None), None
        self.key_entry.insert(0, typed or config.api_key(self.settings, self.provider()))

    def save_key(self):
        self.settings["provider"] = self.provider()
        where = config.set_api_key(self.settings, self.provider(), self.key_entry.get())
        self.refresh_key_notice()
        self.log(t("key_saved_secure" if where == "secure" else "key_saved_file"))

    def save_advanced(self):
        self.settings["model"] = self.model_entry.get().strip()
        try:
            self.settings["delay"] = max(0.0, float(self.delay_entry.get().replace(",", ".")))
        except ValueError:
            pass
        config.save_settings(self.settings)
        self.log(t("saved"))

    def change_language(self, lang):
        if self.running or lang == self.settings.get("language"):
            return
        self.settings["language"] = lang
        config.save_settings(self.settings)
        set_language(lang)
        # rebuild after the click handler has finished (rebuilding inside it breaks on Windows)
        self.after(20, self.build)

    def change_theme(self, theme):
        self.settings["theme"] = theme
        config.save_settings(self.settings)
        ctk.set_appearance_mode(theme)
        self.after(50, lambda: self.ring.winfo_exists() and self.ring.draw())

    # ------------------------------------------------------------ files
    def add_files(self):
        files = filedialog.askopenfilenames(
            title=t("pick_files"),
            filetypes=[("PDF / JPG / PNG", "*.pdf *.png *.jpg *.jpeg *.webp"), ("*", "*.*")])
        if not files:
            return
        config.ensure_dirs()
        for f in files:
            shutil.copy2(f, config.INPUT_DIR / Path(f).name)
        self.log(t("added", n=len(files)))
        self.refresh_counts()

    def make_test(self):
        answer = ctk.CTkInputDialog(text=t("test_prompt"), title=t("test_invoices"),
                                    button_fg_color=ACCENT, button_hover_color=ACCENT_HOVER).get_input()
        try:
            count = max(1, min(500, int(answer)))
        except (TypeError, ValueError):
            return
        from .testdata import generate

        made = generate(count)
        self.log(t("test_made", n=len(made), e=sum(1 for _, note in made if note)))
        self.refresh_counts()
        self.show("home")

    # ------------------------------------------------------------ processing
    def toggle_run(self):
        if self.running:
            self.stop_event.set()
            return
        self.save_key_silently()
        provider = self.provider()
        if not config.api_key(self.settings, provider):
            messagebox.showwarning("AI Invoice Reader", t("no_key"))
            self.show("settings")
            return
        self.running = True
        self.stop_event.clear()
        self.stats = {"ok": 0, "review": 0, "failed": 0}
        self.update_stats()
        self.progress_value = 0.0
        self.ring.draw(0)
        self.bar.set(0)
        self.process_tile.set("■", t("stop"), t("stop_sub"), STOP, STOP_HOVER)
        self.set_running_status(True)
        self.lang_switch.configure(state="disabled")
        threading.Thread(target=self._worker, daemon=True).start()

    def save_key_silently(self):
        self.settings["provider"] = self.provider()
        key = self.key_entry.get().strip()
        if key and key != config.api_key(self.settings, self.provider()):
            config.set_api_key(self.settings, self.provider(), key)
        else:
            config.save_settings(self.settings)

    def _worker(self):
        try:
            result = processor.run(
                self.settings,
                log=lambda line, kind: self.messages.put(("log", (line, kind))),
                progress=lambda d, total: self.messages.put(("progress", (d, total))),
                stop=self.stop_event)
            self.messages.put(("done", result))
        except Exception as e:  # noqa: BLE001 - shown to the user
            self.messages.put(("fail", str(e)))

    def poll(self):
        while not self.messages.empty():
            kind, payload = self.messages.get()
            if kind == "log":
                line, level = payload
                self.log(line, level, stamp=False)
                if level in ("ok", "review") or line.split("] ", 1)[-1].startswith(("ГРЕШКА", "ERROR")):
                    key = {"ok": "ok", "review": "review"}.get(level, "failed")
                    self.stats[key] += 1
                    self.update_stats()
            elif kind == "progress":
                done, total = payload
                self.progress_value = done / total
                self.status_key = ("working", {"d": done, "t": total})
                self.refresh_counts()
            elif kind in ("done", "fail"):
                self.running = False
                self.process_tile.set("▶", t("process"), t("process_sub"), ACCENT, ACCENT_HOVER)
                self.set_running_status(False)
                if kind == "done":
                    self.status_key = ("finished_errors" if payload["failed"] else "finished", {})
                    if payload["total"] == 0:
                        self.status_key = ("idle", {})
                else:
                    self.log(f"{t('error')}: {payload}", "error")
                    messagebox.showerror(t("error"), payload)
                self.refresh_counts()
                self.lang_switch.configure(state="normal")
        self.after(100, self.poll)

    # ------------------------------------------------------------ view helpers
    def set_running_status(self, running):
        self.status_dot.configure(text_color=YELLOW if running else GREEN)
        self.status_label.configure(text=t("status_running" if running else "status_ready"))

    def refresh_counts(self):
        if not hasattr(self, "waiting_label") or not self.waiting_label.winfo_exists():
            return
        self.waiting_label.configure(text=t("waiting", n=len(config.pending_files())))
        key, params = self.status_key
        self.status_text.configure(text=t(key, **params),
                                   text_color=GREEN if key == "finished" else YELLOW
                                   if key == "finished_errors" else MUTED)
        self.bar.set(self.progress_value)
        self.ring.draw(self.progress_value)

    def update_stats(self):
        for key, label in self.stat_labels.items():
            label.configure(text=str(self.stats[key]))

    def new_excel(self):
        """Archive the current Excel file so the next run starts a new, empty one."""
        if self.running:
            messagebox.showinfo("AI Invoice Reader", t("new_excel_running"))
            return
        if not config.EXCEL_PATH.exists():
            messagebox.showinfo("AI Invoice Reader", t("new_excel_none"))
            return
        if not messagebox.askyesno("AI Invoice Reader", t("new_excel_confirm")):
            return
        try:
            dest = excel.archive_workbook(config.EXCEL_PATH, config.ARCHIVE_DIR, config.SEEN_PATH)
        except PermissionError:
            messagebox.showwarning("AI Invoice Reader", t("new_excel_locked"))
            return
        except Exception as e:  # noqa: BLE001 - e.g. a damaged Excel file
            messagebox.showerror(t("error"), str(e))
            return
        self.log(t("new_excel_done", f=dest.name), "ok")
        if messagebox.askyesno("AI Invoice Reader", t("new_excel_done_open", f=dest.name)):
            open_path(config.ARCHIVE_DIR)

    def log(self, line, kind="info", stamp=True):
        if stamp:
            line = processor.write_log(line)
        self.log_lines.append((line, kind))
        self.log_lines = self.log_lines[-500:]
        self.log_box.configure(state="normal")
        self._insert_log(line, kind)
        self.log_box.configure(state="disabled")

    def _insert_log(self, line, kind):
        self.log_box.insert("end", line + "\n", kind)
        self.log_box.see("end")

    def clear_log(self):
        self.log_lines.clear()
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")


def main():
    ctk.set_default_color_theme("blue")
    App().mainloop()


if __name__ == "__main__":
    main()
