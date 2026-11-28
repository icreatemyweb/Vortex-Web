import ast
import base64
import datetime
import hashlib
import html
import json
import operator
import os
import re
import sys
import urllib.request
import webbrowser
import xml.etree.ElementTree as ET
from urllib.parse import quote_plus, urlparse

from PyQt5.QtCore import QSize, QStringListModel, Qt, QThread, QUrl, pyqtSignal
from PyQt5.QtGui import QIcon, QKeySequence, QPixmap
from PyQt5.QtWebEngineCore import QWebEngineUrlRequestInterceptor
from PyQt5.QtWebEngineWidgets import (
    QWebEnginePage,
    QWebEngineProfile,
    QWebEngineSettings,
    QWebEngineView,
)
from PyQt5.QtWidgets import (
    QApplication,
    QComboBox,
    QCompleter,
    QDialog,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QShortcut,
    QTabWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

APP_NAME = "Vortex"
VERSION = "0.2"

CODEX_RULE_1 = {
    "ru": (
        "Кодекс Vortex — 1. Лёгкий как пёрышко, быстрый как машина.\n"
        "• Google — самый стабильный и быстрый движок из наших.\n"
        "• Яндекс — чтобы почитать (сайты не открывает).\n"
        "• DuckDuckGo — открывает все сайты, но не быстрый, как Google."
    ),
    "en": (
        "Vortex Codex — 1. Light as a feather. Fast as a car.\n"
        "• Google — fastest and most stable engine among our options.\n"
        "• Yandex — good for reading results (does not open sites).\n"
        "• DuckDuckGo — opens sites, but not as fast as Google."
    ),
    "az": (
        "Vortex Kodeksi — 1. Lələk kimi yüngül, maşın kimi sürətli.\n"
        "• Google — ən sabit və sürətli mühərrikdir.\n"
        "• Яндекс — oxumaq üçündür (saytları açmır).\n"
        "• DuckDuckGo — saytları açır, amma Google kimi sürətli deyil."
    ),
    "tr": (
        "Vortex Yasası — 1. Tüy kadar hafif, araba kadar hızlı.\n"
        "• Google — en kararlı ve hızlı motorumuz.\n"
        "• Yandex — okumak için (siteleri açmaz).\n"
        "• DuckDuckGo — siteleri açar ama Google kadar hızlı değil."
    ),
    "es": (
        "Código Vortex — 1. Ligero como una pluma, rápido como un coche.\n"
        "• Google — el motor más rápido y estable de los nuestros.\n"
        "• Yandex — para leer resultados (no abre sitios).\n"
        "• DuckDuckGo — abre sitios, pero no es tan rápido como Google."
    ),
    "de": (
        "Vortex-Kodex — 1. Leicht wie eine Feder, schnell wie ein Auto.\n"
        "• Google — der schnellste und stabilste Engine bei uns.\n"
        "• Yandex — zum Lesen (öffnet keine Seiten).\n"
        "• DuckDuckGo — öffnet Seiten, aber nicht so schnell wie Google."
    ),
    "zh": (
        "Vortex 法则 — 1. 轻如羽毛，快如赛车。\n"
        "• Google — 我们这里最稳定、最快的搜索引擎。\n"
        "• Yandex — 适合浏览阅读（不打开网页）。\n"
        "• DuckDuckGo — 可以打开网页，但不如 Google 快。"
    ),
    "it": (
        "Codice Vortex — 1. Leggero come una piuma, veloce come un'auto.\n"
        "• Google — il motore più veloce e stabile tra i nostri.\n"
        "• Yandex — per leggere i risultati (non apre i siti).\n"
        "• DuckDuckGo — apre i siti, ma non è veloce come Google."
    ),
    "fr": (
        "Code Vortex — 1. Léger comme une plume, rapide comme une voiture.\n"
        "• Google — le moteur le plus rapide et stable parmi nos choix.\n"
        "• Yandex — pour lire (n'ouvre pas les sites).\n"
        "• DuckDuckGo — ouvre les sites, mais moins rapide que Google."
    ),
    "ar": (
        "ميثاق Vortex — 1. خفيف كالريشة، سريع كالسيارة.\n"
        "• Google — الأسرع والأكثر استقرارًا لدينا.\n"
        "• Yandex — للقراءة (لا يفتح المواقع).\n"
        "• DuckDuckGo — يفتح المواقع ولكن ليس بسرعة Google."
    ),
}

VORTEX_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 512 512">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1e293b"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <linearGradient id="boltGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="50%" stop-color="#6366f1"/>
      <stop offset="100%" stop-color="#a855f7"/>
    </linearGradient>
  </defs>
  <rect x="24" y="24" width="464" height="464" rx="116" fill="url(#bgGrad)"/>
  <circle cx="256" cy="256" r="148" fill="none" stroke="#38bdf8" stroke-width="10" stroke-dasharray="36 22" opacity="0.7"/>
  <path d="M286 96 L146 276 H244 L222 416 L366 232 H266 Z" fill="url(#boltGrad)"/>
</svg>"""

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")
SHORTCUTS_FILE = os.path.join(BASE_DIR, "shortcuts.json")
BOOKMARKS_FILE = os.path.join(BASE_DIR, "bookmarks.json")
HISTORY_FILE = os.path.join(BASE_DIR, "search_history.json")
VISIT_HISTORY_FILE = os.path.join(BASE_DIR, "visit_history.json")
ICONS_DIR = os.path.join(BASE_DIR, "icons_cache")
PROFILE_DIR = os.path.join(BASE_DIR, "profile_data")
DOWNLOADS_DIR = os.path.join(os.path.expanduser("~"), "Downloads")

os.makedirs(ICONS_DIR, exist_ok=True)
os.makedirs(PROFILE_DIR, exist_ok=True)
os.makedirs(DOWNLOADS_DIR, exist_ok=True)

CHROME_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

SEARCH_MODES = {
    "VortexEngine": "Vortex Движок",
    "Google": "Google (стабильный и быстрый)",
    "DuckDuckGo": "DuckDuckGo (открывает все сайты)",
    "Yandex": "Яндекс (почитать)",
}

EXTERNAL_SEARCH_URLS = {
    "DuckDuckGo": "https://duckduckgo.com/?q=",
    "Google": "https://www.google.com/search?q=",
    "Yandex": "https://yandex.ru/search/?text=",
}

ACCENT_COLORS = {
    "Sky Blue": "#38bdf8",
    "Indigo": "#6366f1",
    "Emerald": "#10b981",
    "Amber": "#f59e0b",
    "Rose": "#f43f5e",
}

LANGUAGES = {
    "en": "English",
    "ru": "Русский",
    "az": "Azərbaycan",
    "tr": "Türkçe",
    "es": "Español",
    "de": "Deutsch",
    "zh": "中文 (普通话)",
    "it": "Italiano",
    "fr": "Français",
    "ar": "العربية",
}

NEWS_RSS_BY_LANG = {
    "en": "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en",
    "ru": "https://news.google.com/rss?hl=ru&gl=RU&ceid=RU:ru",
    "az": "https://news.google.com/rss?hl=az&gl=AZ&ceid=AZ:az",
    "tr": "https://news.google.com/rss?hl=tr&gl=TR&ceid=TR:tr",
    "es": "https://news.google.com/rss?hl=es&gl=ES&ceid=ES:es",
    "de": "https://news.google.com/rss?hl=de&gl=DE&ceid=DE:de",
    "zh": "https://news.google.com/rss?hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
    "it": "https://news.google.com/rss?hl=it&gl=IT&ceid=IT:it",
    "fr": "https://news.google.com/rss?hl=fr&gl=FR&ceid=FR:fr",
    "ar": "https://news.google.com/rss?hl=ar&gl=AE&ceid=AE:ar",
}

AD_BLOCK_DOMAINS = (
    "doubleclick.net",
    "googlesyndication.com",
    "googleadservices.com",
    "adservice.google.",
    "an.yandex.ru",
    "mc.yandex.ru",
    "ads.yahoo.com",
    "adnxs.com",
    "criteo.com",
    "taboola.com",
    "outbrain.com",
    "popads.net",
)

TRANSLATIONS = {
    "en": {
        "new_tab": "New Tab",
        "back": "Back",
        "forward": "Forward",
        "reload": "Reload",
        "home": "Home",
        "url_placeholder": "Enter URL or search with Vortex...",
        "add_shortcut": "+ Add shortcut",
        "shortcut_title": "Shortcut name",
        "shortcut_url": "Website URL (e.g. youtube.com)",
        "settings": "Settings",
        "language": "Language",
        "search_mode": "Search engine",
        "theme": "Theme",
        "theme_dark": "Soft Dark",
        "theme_light": "Light",
        "accent": "Accent color",
        "lite_mode": "Lite mode (no images / weak PCs)",
        "adblock": "Ad & tracker blocker",
        "on": "Enabled",
        "off": "Disabled",
        "news_title": "Live News",
        "news_loading": "Loading fresh headlines...",
        "news_error": "Could not load news.",
        "refresh_news": "↻ Refresh",
        "show_news": "Show live news",
        "save_file": "Save file",
        "download_done": "Downloaded: ",
        "save": "Save",
        "bookmarks": "Bookmarks",
        "add_bookmark": "Bookmark added!",
        "history": "History",
        "clear_history": "Clear history",
        "open_external": "Open in external browser",
        "ai_title": "Vortex AI Assistant",
        "ai_placeholder": "Ask Vortex AI (math, time, search, open site)...",
    },
    "ru": {
        "new_tab": "Новая вкладка",
        "back": "Назад",
        "forward": "Вперёд",
        "reload": "Обновить",
        "home": "Домой",
        "url_placeholder": "Введите адрес сайта или запрос для Vortex...",
        "add_shortcut": "+ Добавить ярлык",
        "shortcut_title": "Название ярлыка",
        "shortcut_url": "Ссылка на сайт (например, youtube.com)",
        "settings": "Настройки",
        "language": "Язык",
        "search_mode": "Поисковый движок",
        "theme": "Тема оформления",
        "theme_dark": "Мягкая тёмная",
        "theme_light": "Светлая",
        "accent": "Цвет акцента",
        "lite_mode": "Лёгкий режим (без картинок / слабые ПК)",
        "adblock": "Блокировщик рекламы и трекеров",
        "on": "Включён",
        "off": "Выключен",
        "news_title": "Живые новости",
        "news_loading": "Загружаем свежие новости...",
        "news_error": "Не удалось загрузить новости.",
        "refresh_news": "↻ Обновить",
        "show_news": "Показывать новости на главной",
        "save_file": "Сохранить файл",
        "download_done": "Скачано: ",
        "save": "Сохранить",
        "bookmarks": "Закладки",
        "add_bookmark": "Страница добавлена в закладки!",
        "history": "История",
        "clear_history": "Очистить историю",
        "open_external": "Открыть в обычном браузере",
        "ai_title": "Vortex AI Помощник",
        "ai_placeholder": "Напиши Vortex AI (пример, время, поиск, открыть сайт)...",
    },
}

DEFAULT_SETTINGS = {
    "lang": "ru",
    "search_mode": "VortexEngine",
    "theme": "dark",
    "accent": "Sky Blue",
    "lite_mode": False,
    "show_news": True,
    "adblock": True,
}

DEFAULT_SHORTCUTS = [
    {"title": "YouTube", "url": "https://www.youtube.com"},
    {"title": "Poki", "url": "https://poki.com"},
    {"title": "GitHub", "url": "https://github.com"},
    {"title": "Vortex", "url": "https://duckduckgo.com"},
]

DEFAULT_BOOKMARKS = [
    {"title": "Google", "url": "https://www.google.com"},
    {"title": "DuckDuckGo", "url": "https://duckduckgo.com"},
]


class VortexAdBlockInterceptor(QWebEngineUrlRequestInterceptor):
    def __init__(self, browser_window):
        super().__init__()
        self.browser = browser_window

    def interceptRequest(self, info):
        if not self.browser.settings.get("adblock", True):
            return
        url = info.requestUrl().toString().lower()
        for bad in AD_BLOCK_DOMAINS:
            if bad in url:
                info.block(True)
                return


class VortexLocalAI:
    """Встроенный офлайн/онлайн ИИ-помощник Vortex на собственной логике."""

    OPS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.USub: operator.neg,
    }

    def _safe_eval(self, node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in self.OPS:
            return self.OPS[type(node.op)](self._safe_eval(node.left), self._safe_eval(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in self.OPS:
            return self.OPS[type(node.op)](self._safe_eval(node.operand))
        raise ValueError("unsupported")

    def reply(self, text, browser_window):
        raw = text.strip()
        low = raw.lower()

        if any(w in low for w in ("время", "который час", "time", "saat", "дата", "число", "date", "tarix")):
            now = datetime.datetime.now()
            return f"Сейчас {now.strftime('%H:%M:%S')}, дата: {now.strftime('%d.%m.%Y')}."

        if low.startswith(("открой ", "open ", "aç ")):
            target = raw.split(" ", 1)[1].strip()
            url = normalize_url(target) if "." in target else f"https://www.google.com/search?q={quote_plus(target)}"
            browser_window.open_url(url)
            return f"Открываю: {url}"

        if low.startswith(("найди ", "поищи ", "search ", "axtar ")):
            q = raw.split(" ", 1)[1].strip()
            browser_window.url_bar.setText(q)
            browser_window.navigate_to_url_bar()
            return f"Запустил поиск по запросу «{q}»."

        cleaned_math = re.sub(r"[^0-9+\-*/().%^ ]", "", low).replace("^", "**").strip()
        if cleaned_math and any(ch.isdigit() for ch in cleaned_math) and any(op in cleaned_math for op in "+-*/%"):
            try:
                tree = ast.parse(cleaned_math, mode="eval")
                res = self._safe_eval(tree.body)
                if isinstance(res, float) and res.is_integer():
                    res = int(res)
                return f"Ответ: {cleaned_math} = {res}"
            except Exception:
                pass

        if any(w in low for w in ("привет", "салам", "hello", "hi", "salam", "merhaba")):
            return (
                "Салам! Я встроенный помощник Vortex AI. Могу посчитать пример, "
                "подсказать время, открыть сайт («открой youtube.com») или найти информацию («найди ...»)."
            )

        if any(w in low for w in ("кодекс", "правил", "движок", "engine")):
            return (
                "По Кодексу Vortex: лёгкий как пёрышко, быстрый как машина. Google — самый быстрый и стабильный, "
                "Яндекс — чтобы почитать, DuckDuckGo — открывает все сайты, но не быстрый, как Google."
            )

        quick, results = browser_window.search_engine.collect_results(
            raw, lang=browser_window.settings.get("lang", "ru")
        )
        if quick and quick.get("snippet"):
            return f"{quick['snippet'][:360]}..."
        if results:
            top = results[0]
            return f"{top['title']}: {top['snippet'][:300]}"
        return (
            "Не нашёл готового короткого ответа офлайн. Напиши «найди "
            + raw
            + "», и я открою полную выдачу в браузере!"
        )


class VortexSearchEngine:
    """Свой движок поиска Vortex: объединяет быстрые ответы, энциклопедию и внешние выдачи."""

    def __init__(self, history_path):
        self.history_path = history_path

    def record_query(self, query):
        q = query.strip()
        if not q:
            return
        hist = load_json(self.history_path, [])
        if q in hist:
            hist.remove(q)
        hist.insert(0, q)
        save_json(self.history_path, hist[:25])

    def get_history(self):
        return load_json(self.history_path, [])

    def _fetch_json(self, url, timeout=5):
        req = urllib.request.Request(url, headers={"User-Agent": CHROME_USER_AGENT})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", errors="ignore"))

    def collect_results(self, query, lang="ru"):
        q_enc = quote_plus(query)
        results = []
        quick_answer = None

        try:
            ddg_data = self._fetch_json(
                f"https://api.duckduckgo.com/?q={q_enc}&format=json&no_html=1&skip_disambig=1"
            )
            abs_text = (ddg_data.get("AbstractText") or "").strip()
            abs_url = (ddg_data.get("AbstractURL") or "").strip()
            abs_src = (ddg_data.get("AbstractSource") or APP_NAME).strip()
            if abs_text:
                quick_answer = {
                    "title": f"Быстрый ответ ({abs_src})",
                    "snippet": abs_text,
                    "url": abs_url,
                }
            for item in ddg_data.get("RelatedTopics", [])[:6]:
                if isinstance(item, dict) and item.get("Text") and item.get("FirstURL"):
                    results.append({
                        "source": "Vortex Index",
                        "title": item["Text"].split(" - ")[0][:90],
                        "snippet": item["Text"],
                        "url": item["FirstURL"],
                    })
        except Exception:
            pass

        wiki_lang = lang if lang in ("ru", "en", "az", "tr", "es", "de", "zh", "it", "fr", "ar") else "ru"
        try:
            wiki_data = self._fetch_json(
                f"https://{wiki_lang}.wikipedia.org/w/api.php?action=opensearch&search={q_enc}&limit=4&format=json"
            )
            if isinstance(wiki_data, list) and len(wiki_data) >= 4:
                titles = wiki_data[1] or []
                descs = wiki_data[2] or []
                links = wiki_data[3] or []
                for i in range(min(len(titles), len(links))):
                    desc = descs[i] if i < len(descs) and descs[i] else "Статья энциклопедии"
                    results.append({
                        "source": "Wiki",
                        "title": titles[i],
                        "snippet": desc,
                        "url": links[i],
                    })
        except Exception:
            pass

        return quick_answer, results

    def render_html(self, query, accent_hex, is_dark, lang="ru"):
        self.record_query(query)
        q_esc = html.escape(query)
        q_enc = quote_plus(query)
        logo_uri = html.escape(get_brand_logo_data_uri())

        bg = "#1e2430" if is_dark else "#f1f5f9"
        card = "#283040" if is_dark else "#ffffff"
        fg = "#e6edf7" if is_dark else "#0f172a"
        muted = "#94a3b8" if is_dark else "#475569"
        border = "#3d4a63" if is_dark else "#cbd5e1"

        quick, items = self.collect_results(query, lang=lang)

        quick_block = ""
        if quick:
            src_link = (
                f'<div style="margin-top:8px;"><a href="{html.escape(quick["url"])}" '
                f'style="color:{accent_hex};text-decoration:none;font-size:13px;">Открыть источник →</a></div>'
                if quick.get("url")
                else ""
            )
            quick_block = f"""
            <div class="card answer-card">
                <div class="tag" style="color:{accent_hex};">{html.escape(quick["title"])}</div>
                <div class="snippet">{html.escape(quick["snippet"])}</div>
                {src_link}
            </div>
            """

        cards_list = []
        for r in items:
            cards_list.append(f"""
            <div class="card">
                <div class="meta">{html.escape(r["source"])} • {html.escape(get_domain(r["url"]))}</div>
                <a class="title" href="{html.escape(r["url"])}">{html.escape(r["title"])}</a>
                <div class="snippet">{html.escape(r["snippet"])}</div>
            </div>
            """)

        if not cards_list:
            cards_list.append(f"""
            <div class="card">
                <div class="snippet" style="color:{muted};">
                    По запросу <b>{q_esc}</b> найдено мало прямых карточек — переключись на один из внешних источников сверху.
                </div>
            </div>
            """)

        recent_chips = [
            f'<span class="chip">{html.escape(hq)}</span>'
            for hq in self.get_history()[:6]
            if hq != query
        ]
        history_html = (
            f'<div class="history"><span style="color:{muted};font-size:12px;">Недавние:</span> {"".join(recent_chips)}</div>'
            if recent_chips
            else ""
        )

        return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>{q_esc} — {APP_NAME} Движок</title>
<style>
  body {{
    margin: 0; padding: 26px; font-family: 'Segoe UI', Arial, sans-serif;
    background: {bg}; color: {fg};
  }}
  .wrap {{ max-width: 860px; margin: 0 auto; }}
  .header {{ display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }}
  .header img {{ width: 36px; height: 36px; border-radius: 9px; }}
  .brand {{ font-size: 22px; font-weight: 700; color: {accent_hex}; }}
  .badge {{
    font-size: 11px; padding: 3px 8px; border-radius: 999px;
    border: 1px solid {border}; color: {muted};
  }}
  .sub {{ font-size: 14px; color: {muted}; margin-bottom: 14px; }}
  .bar {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 14px; }}
  .btn {{
    padding: 8px 14px; border-radius: 8px; background: {card}; color: {fg};
    border: 1px solid {border}; text-decoration: none; font-size: 13px;
  }}
  .btn:hover {{ border-color: {accent_hex}; }}
  .history {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 18px; }}
  .chip {{
    font-size: 12px; padding: 4px 10px; border-radius: 999px;
    background: {card}; border: 1px solid {border}; color: {muted};
  }}
  .card {{
    background: {card}; border: 1px solid {border}; border-radius: 12px;
    padding: 15px 18px; margin-bottom: 12px;
  }}
  .answer-card {{ border-left: 4px solid {accent_hex}; }}
  .tag {{ font-size: 12px; font-weight: 700; margin-bottom: 6px; }}
  .meta {{ font-size: 11px; color: {muted}; margin-bottom: 4px; }}
  .title {{
    display: block; font-size: 16px; font-weight: 600;
    color: {accent_hex}; text-decoration: none; margin-bottom: 6px;
  }}
  .title:hover {{ text-decoration: underline; }}
  .snippet {{ font-size: 13px; line-height: 1.5; color: {fg}; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <img src="{logo_uri}" alt="{APP_NAME}">
    <div class="brand">{APP_NAME} Search Engine</div>
    <div class="badge">v{VERSION}</div>
  </div>
  <div class="sub">Результаты по запросу: <strong>{q_esc}</strong></div>
  <div class="bar">
    <a class="btn" href="https://www.google.com/search?q={q_enc}">Открыть в Google</a>
    <a class="btn" href="https://duckduckgo.com/?q={q_enc}">Открыть в DuckDuckGo</a>
    <a class="btn" href="https://yandex.ru/search/?text={q_enc}">Открыть в Яндексе</a>
  </div>
  {history_html}
  {quick_block}
  {"".join(cards_list)}
</div>
</body>
</html>"""


def get_brand_logo_data_uri():
    logo_png = os.path.join(BASE_DIR, "logo.png")
    if os.path.exists(logo_png) and os.path.getsize(logo_png) > 0:
        with open(logo_png, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        return f"data:image/png;base64,{b64}"
    b64 = base64.b64encode(VORTEX_SVG.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def get_brand_qpixmap(size=28):
    logo_png = os.path.join(BASE_DIR, "logo.png")
    if os.path.exists(logo_png) and os.path.getsize(logo_png) > 0:
        pm = QPixmap(logo_png)
        if not pm.isNull():
            return pm.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    pm = QPixmap()
    pm.loadFromData(VORTEX_SVG.encode("utf-8"))
    if not pm.isNull():
        return pm.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    return QPixmap(size, size)


def build_logo_override_js(logo_uri):
    uri_js = json.dumps(logo_uri)
    return f"""
    (function() {{
        const VORTEX_LOGO = {uri_js};
        function makeLogoImg(w, h) {{
            const img = document.createElement('img');
            img.src = VORTEX_LOGO;
            img.alt = 'Vortex';
            img.style.width = (w > 10 ? w : 36) + 'px';
            img.style.height = (h > 10 ? h : 36) + 'px';
            img.style.objectFit = 'contain';
            img.style.borderRadius = '50%';
            img.style.display = 'inline-block';
            img.dataset.vortexReplaced = '1';
            return img;
        }}

        function replaceLogos() {{
            const imgSelectors = [
                'img[alt*="Google" i]',
                'img[alt*="DuckDuckGo" i]',
                'img[alt*="Yandex" i]',
                'img[alt*="Яндекс" i]',
                'img[alt*="Алиса" i]',
                'a[aria-label*="Google" i] img',
                'a[aria-label*="DuckDuckGo" i] img',
                'a[aria-label*="Yandex" i] img',
                'a[aria-label*="Яндекс" i] img',
                'header img',
                '#logo img',
                '.logo img'
            ];
            document.querySelectorAll(imgSelectors.join(',')).forEach(img => {{
                if (img.dataset.vortexReplaced) return;
                const rect = img.getBoundingClientRect();
                if (rect.width > 0 && rect.width <= 240) {{
                    img.src = VORTEX_LOGO;
                    img.srcset = '';
                    img.style.objectFit = 'contain';
                    img.style.borderRadius = '10px';
                    img.dataset.vortexReplaced = '1';
                }}
            }});

            const containerSelectors = [
                'a#logo',
                'a[aria-label*="Google" i]',
                'a[aria-label*="DuckDuckGo" i]',
                'a[aria-label*="Yandex" i]',
                'a[aria-label*="Яндекс" i]',
                'a[title*="Google" i]',
                'a[title*="DuckDuckGo" i]',
                'a[title*="Яндекс" i]',
                'a[class*="logo" i]',
                'div[class*="logo" i]',
                'span[class*="logo" i]',
                'svg[aria-label*="Google" i]',
                'svg[aria-label*="DuckDuckGo" i]',
                'svg[aria-label*="Yandex" i]',
                'svg[aria-label*="Яндекс" i]'
            ];
            document.querySelectorAll(containerSelectors.join(',')).forEach(el => {{
                if (el.dataset.vortexReplaced) return;
                const rect = el.getBoundingClientRect();
                if (rect.width >= 18 && rect.width <= 220 && rect.height >= 18 && rect.height <= 120) {{
                    if (el.querySelector('input, textarea')) return;
                    const w = Math.min(rect.width, 96);
                    const h = Math.min(rect.height, 44);
                    if (el.tagName.toLowerCase() === 'svg') {{
                        const img = makeLogoImg(w, h);
                        el.replaceWith(img);
                    }} else {{
                        el.style.backgroundImage = 'none';
                        el.innerHTML = '';
                        el.appendChild(makeLogoImg(w, h));
                        el.dataset.vortexReplaced = '1';
                    }}
                }}
            }});
        }}

        replaceLogos();
        setTimeout(replaceLogos, 300);
        setTimeout(replaceLogos, 900);
        setTimeout(replaceLogos, 2000);
    }})();
    """


def t_str(lang, key):
    pack = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    return pack.get(key) or TRANSLATIONS["en"].get(key, key)


def load_json(path, default):
    if not os.path.exists(path):
        save_json(path, default)
        return json.loads(json.dumps(default))
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return json.loads(json.dumps(default))


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def is_url_input(text):
    text = text.strip()
    if not text or " " in text:
        return False
    if text.startswith(("http://", "https://", "file://", "about:", "localhost")):
        return True
    return "." in text


def normalize_url(text):
    text = text.strip()
    if not text:
        return "about:blank"
    if not text.startswith(("http://", "https://", "file://", "about:")):
        return "https://" + text
    return text


def get_domain(url):
    try:
        return urlparse(url).netloc or url
    except Exception:
        return url


def get_cached_icon_path(url):
    domain = get_domain(url)
    h = hashlib.md5(domain.encode("utf-8")).hexdigest()
    return os.path.join(ICONS_DIR, f"{h}.png")


class IconLoaderThread(QThread):
    icon_ready = pyqtSignal(str, str)

    def __init__(self, urls):
        super().__init__()
        self.urls = urls

    def run(self):
        for url in self.urls:
            path = get_cached_icon_path(url)
            if os.path.exists(path) and os.path.getsize(path) > 0:
                self.icon_ready.emit(url, path)
                continue
            domain = get_domain(url)
            api_url = f"https://www.google.com/s2/favicons?sz=64&domain={quote_plus(domain)}"
            try:
                req = urllib.request.Request(api_url, headers={"User-Agent": CHROME_USER_AGENT})
                with urllib.request.urlopen(req, timeout=5) as resp:
                    data = resp.read()
                    if data:
                        with open(path, "wb") as f:
                            f.write(data)
                        self.icon_ready.emit(url, path)
            except Exception:
                pass


class NewsLoaderThread(QThread):
    news_ready = pyqtSignal(list)
    news_failed = pyqtSignal()

    def __init__(self, lang):
        super().__init__()
        self.lang = lang

    def run(self):
        rss_url = NEWS_RSS_BY_LANG.get(self.lang, NEWS_RSS_BY_LANG["en"])
        try:
            req = urllib.request.Request(rss_url, headers={"User-Agent": CHROME_USER_AGENT})
            with urllib.request.urlopen(req, timeout=6) as resp:
                xml_data = resp.read()
            root = ET.fromstring(xml_data)
            items = []
            for item in root.findall(".//item")[:8]:
                title_el = item.find("title")
                link_el = item.find("link")
                if title_el is not None and link_el is not None:
                    items.append((title_el.text or "", link_el.text or ""))
            self.news_ready.emit(items)
        except Exception:
            self.news_failed.emit()


class StartPage(QWidget):
    def __init__(self, browser_window):
        super().__init__()
        self.browser = browser_window
        self.icon_buttons = {}
        self.news_items_cache = []
        self.icon_thread = None
        self.news_thread = None
        self.init_ui()

    def t(self, key):
        return t_str(self.browser.settings.get("lang", "ru"), key)

    def init_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        root_layout.addWidget(scroll)

        container = QWidget()
        scroll.setWidget(container)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(28, 22, 28, 22)
        layout.setSpacing(16)

        top_bar = QHBoxLayout()
        self.logo_lbl = QLabel()
        self.logo_lbl.setPixmap(get_brand_qpixmap(32))

        brand = QLabel(f"{APP_NAME} v{VERSION}")
        brand.setStyleSheet("font-size: 20px; font-weight: bold;")

        self.lang_combo = QComboBox()
        for code, name in LANGUAGES.items():
            self.lang_combo.addItem(name, code)
        self.lang_combo.currentIndexChanged.connect(self.on_lang_changed)

        self.add_btn = QPushButton()
        self.add_btn.clicked.connect(self.add_shortcut)

        self.settings_btn = QPushButton()
        self.settings_btn.clicked.connect(self.browser.open_settings)

        top_bar.addWidget(self.logo_lbl)
        top_bar.addWidget(brand)
        top_bar.addStretch()
        top_bar.addWidget(QLabel("🌐"))
        top_bar.addWidget(self.lang_combo)
        top_bar.addWidget(self.add_btn)
        top_bar.addWidget(self.settings_btn)
        layout.addLayout(top_bar)

        self.codex_banner = QLabel()
        self.codex_banner.setWordWrap(True)
        self.codex_banner.setStyleSheet("padding: 12px 16px; border-radius: 10px; font-size: 13px;")
        layout.addWidget(self.codex_banner)

        self.shortcuts_grid = QGridLayout()
        self.shortcuts_grid.setSpacing(14)
        layout.addLayout(self.shortcuts_grid)

        news_header = QHBoxLayout()
        self.news_label = QLabel()
        self.news_label.setStyleSheet("font-size: 17px; font-weight: bold; margin-top: 6px;")
        self.refresh_news_btn = QPushButton()
        self.refresh_news_btn.clicked.connect(self.load_live_news)
        news_header.addWidget(self.news_label)
        news_header.addStretch()
        news_header.addWidget(self.refresh_news_btn)
        layout.addLayout(news_header)

        self.news_box = QWidget()
        self.news_layout = QVBoxLayout(self.news_box)
        self.news_layout.setContentsMargins(0, 0, 0, 0)
        self.news_layout.setSpacing(8)
        layout.addWidget(self.news_box)

        layout.addStretch()
        self.refresh_ui()
        self.load_live_news()

    def on_lang_changed(self):
        code = self.lang_combo.currentData()
        self.browser.set_language(code)
        self.load_live_news()

    def add_shortcut(self):
        title, ok1 = QInputDialog.getText(self, self.t("add_shortcut"), self.t("shortcut_title"))
        if not ok1 or not title.strip():
            return
        url, ok2 = QInputDialog.getText(self, self.t("add_shortcut"), self.t("shortcut_url"))
        if not ok2 or not url.strip():
            return
        self.browser.shortcuts.append({"title": title.strip(), "url": normalize_url(url)})
        save_json(SHORTCUTS_FILE, self.browser.shortcuts)
        self.browser.refresh_all_start_pages()

    def remove_shortcut(self, index):
        if 0 <= index < len(self.browser.shortcuts):
            self.browser.shortcuts.pop(index)
            save_json(SHORTCUTS_FILE, self.browser.shortcuts)
            self.browser.refresh_all_start_pages()

    def refresh_ui(self):
        lang = self.browser.settings.get("lang", "ru")
        self.logo_lbl.setPixmap(get_brand_qpixmap(32))
        self.lang_combo.blockSignals(True)
        idx = self.lang_combo.findData(lang)
        if idx >= 0:
            self.lang_combo.setCurrentIndex(idx)
        self.lang_combo.blockSignals(False)

        is_dark = self.browser.settings.get("theme", "dark") == "dark"
        card_bg = "#283040" if is_dark else "#ffffff"
        card_border = "#3d4a63" if is_dark else "#d6dde8"
        text_color = "#e6edf7" if is_dark else "#0f172a"

        self.codex_banner.setText(CODEX_RULE_1.get(lang, CODEX_RULE_1["en"]))
        self.codex_banner.setStyleSheet(
            f"background: {card_bg}; color: {text_color}; "
            f"border: 1px solid {card_border}; border-radius: 10px; padding: 12px 16px; font-size: 13px;"
        )

        self.add_btn.setText(self.t("add_shortcut"))
        self.settings_btn.setText(f"⚙ {self.t('settings')}")
        self.news_label.setText(f"📰 {self.t('news_title')}")
        self.refresh_news_btn.setText(self.t("refresh_news"))

        while self.shortcuts_grid.count():
            item = self.shortcuts_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.icon_buttons.clear()

        cols = 4
        urls_to_fetch = []
        for i, sc in enumerate(self.browser.shortcuts):
            card = QWidget()
            card.setStyleSheet(
                f"background: {card_bg}; color: {text_color}; "
                f"border: 1px solid {card_border}; border-radius: 12px;"
            )
            c_layout = QVBoxLayout(card)
            c_layout.setContentsMargins(8, 6, 8, 10)
            c_layout.setSpacing(4)

            top_row = QHBoxLayout()
            del_btn = QPushButton("×")
            del_btn.setFixedSize(22, 22)
            del_btn.setStyleSheet("border: none; font-weight: bold; background: transparent;")
            del_btn.clicked.connect(lambda _, idx=i: self.remove_shortcut(idx))
            top_row.addStretch()
            top_row.addWidget(del_btn)
            c_layout.addLayout(top_row)

            open_btn = QPushButton(f"  {sc['title']}")
            open_btn.setIconSize(QSize(28, 28))
            open_btn.setStyleSheet(
                "border: none; font-size: 15px; font-weight: bold; padding: 10px; background: transparent;"
            )
            icon_path = get_cached_icon_path(sc["url"])
            if os.path.exists(icon_path) and os.path.getsize(icon_path) > 0:
                open_btn.setIcon(QIcon(QPixmap(icon_path)))
            else:
                open_btn.setIcon(QIcon(get_brand_qpixmap(28)))
                urls_to_fetch.append(sc["url"])

            open_btn.clicked.connect(lambda _, u=sc["url"]: self.browser.open_url(u))
            c_layout.addWidget(open_btn)
            self.icon_buttons.setdefault(sc["url"], []).append(open_btn)

            self.shortcuts_grid.addWidget(card, i // cols, i % cols)

        if urls_to_fetch:
            self.icon_thread = IconLoaderThread(urls_to_fetch)
            self.icon_thread.icon_ready.connect(self.on_icon_loaded)
            self.icon_thread.start()

        show_news = self.browser.settings.get("show_news", True) and not self.browser.settings.get("lite_mode", False)
        self.news_label.setVisible(show_news)
        self.refresh_news_btn.setVisible(show_news)
        self.news_box.setVisible(show_news)
        if show_news and self.news_items_cache:
            self.render_news(self.news_items_cache)

    def on_icon_loaded(self, url, path):
        pix = QPixmap(path)
        if pix.isNull():
            return
        for btn in self.icon_buttons.get(url, []):
            try:
                btn.setIcon(QIcon(pix))
            except RuntimeError:
                pass

    def load_live_news(self):
        show_news = self.browser.settings.get("show_news", True) and not self.browser.settings.get("lite_mode", False)
        if not show_news:
            return
        self.clear_news_box()
        self.news_layout.addWidget(QLabel(self.t("news_loading")))
        lang = self.browser.settings.get("lang", "ru")
        self.news_thread = NewsLoaderThread(lang)
        self.news_thread.news_ready.connect(self.on_news_loaded)
        self.news_thread.news_failed.connect(self.on_news_failed)
        self.news_thread.start()

    def clear_news_box(self):
        while self.news_layout.count():
            item = self.news_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def on_news_loaded(self, items):
        self.news_items_cache = items
        self.render_news(items)

    def on_news_failed(self):
        self.clear_news_box()
        self.news_layout.addWidget(QLabel(self.t("news_error")))

    def render_news(self, items):
        self.clear_news_box()
        is_dark = self.browser.settings.get("theme", "dark") == "dark"
        bg = "#283040" if is_dark else "#ffffff"
        fg = "#e6edf7" if is_dark else "#0f172a"
        border = "#3d4a63" if is_dark else "#cbd5e1"
        for title, link in items:
            btn = QPushButton(f"•  {title}")
            btn.setStyleSheet(
                f"text-align: left; padding: 10px 14px; border-radius: 8px; "
                f"background: {bg}; color: {fg}; border: 1px solid {border}; font-size: 13px;"
            )
            btn.clicked.connect(lambda _, u=link: self.browser.open_url(u))
            self.news_layout.addWidget(btn)


class SettingsDialog(QDialog):
    """Увеличенное окно настроек Vortex."""

    def __init__(self, browser_window):
        super().__init__(browser_window)
        self.browser = browser_window
        self.setWindowTitle(f"{APP_NAME} — {self.t('settings')}")
        self.resize(640, 520)
        self.setMinimumSize(580, 460)
        self.init_ui()

    def t(self, key):
        return t_str(self.browser.settings.get("lang", "ru"), key)

    def init_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 22, 24, 22)
        outer.setSpacing(16)

        header_row = QHBoxLayout()
        icon_lbl = QLabel()
        icon_lbl.setPixmap(get_brand_qpixmap(36))
        title_lbl = QLabel(f"{APP_NAME} v{VERSION} — {self.t('settings')}")
        title_lbl.setStyleSheet("font-size: 20px; font-weight: bold;")
        header_row.addWidget(icon_lbl)
        header_row.addWidget(title_lbl)
        header_row.addStretch()
        outer.addLayout(header_row)

        form = QFormLayout()
        form.setVerticalSpacing(14)
        form.setHorizontalSpacing(18)

        self.lang_box = QComboBox()
        self.lang_box.setMinimumHeight(36)
        for code, name in LANGUAGES.items():
            self.lang_box.addItem(name, code)
        idx = self.lang_box.findData(self.browser.settings.get("lang", "ru"))
        if idx >= 0:
            self.lang_box.setCurrentIndex(idx)
        form.addRow(self.t("language"), self.lang_box)

        self.mode_box = QComboBox()
        self.mode_box.setMinimumHeight(36)
        for code, label in SEARCH_MODES.items():
            self.mode_box.addItem(label, code)
        m_idx = self.mode_box.findData(self.browser.settings.get("search_mode", "VortexEngine"))
        if m_idx >= 0:
            self.mode_box.setCurrentIndex(m_idx)
        form.addRow(self.t("search_mode"), self.mode_box)

        self.theme_box = QComboBox()
        self.theme_box.setMinimumHeight(36)
        self.theme_box.addItem(self.t("theme_dark"), "dark")
        self.theme_box.addItem(self.t("theme_light"), "light")
        t_idx = self.theme_box.findData(self.browser.settings.get("theme", "dark"))
        if t_idx >= 0:
            self.theme_box.setCurrentIndex(t_idx)
        form.addRow(self.t("theme"), self.theme_box)

        self.accent_box = QComboBox()
        self.accent_box.setMinimumHeight(36)
        for name in ACCENT_COLORS:
            self.accent_box.addItem(name)
        self.accent_box.setCurrentText(self.browser.settings.get("accent", "Sky Blue"))
        form.addRow(self.t("accent"), self.accent_box)

        self.lite_btn = QPushButton()
        self.lite_btn.setMinimumHeight(36)
        self.lite_btn.setCheckable(True)
        lite_on = bool(self.browser.settings.get("lite_mode", False))
        self.lite_btn.setChecked(lite_on)
        self.lite_btn.toggled.connect(lambda c: self.lite_btn.setText(self.t("on") if c else self.t("off")))
        self.lite_btn.setText(self.t("on") if lite_on else self.t("off"))
        form.addRow(self.t("lite_mode"), self.lite_btn)

        self.adblock_btn = QPushButton()
        self.adblock_btn.setMinimumHeight(36)
        self.adblock_btn.setCheckable(True)
        ad_on = bool(self.browser.settings.get("adblock", True))
        self.adblock_btn.setChecked(ad_on)
        self.adblock_btn.toggled.connect(lambda c: self.adblock_btn.setText(self.t("on") if c else self.t("off")))
        self.adblock_btn.setText(self.t("on") if ad_on else self.t("off"))
        form.addRow(self.t("adblock"), self.adblock_btn)

        self.news_btn = QPushButton()
        self.news_btn.setMinimumHeight(36)
        self.news_btn.setCheckable(True)
        news_on = bool(self.browser.settings.get("show_news", True))
        self.news_btn.setChecked(news_on)
        self.news_btn.toggled.connect(lambda c: self.news_btn.setText(self.t("on") if c else self.t("off")))
        self.news_btn.setText(self.t("on") if news_on else self.t("off"))
        form.addRow(self.t("show_news"), self.news_btn)

        outer.addLayout(form)
        outer.addStretch()

        save_btn = QPushButton(self.t("save"))
        save_btn.setMinimumHeight(42)
        save_btn.setStyleSheet("font-size: 15px; font-weight: bold;")
        save_btn.clicked.connect(self.save_settings)
        outer.addWidget(save_btn)

    def save_settings(self):
        self.browser.settings["lang"] = self.lang_box.currentData()
        self.browser.settings["search_mode"] = self.mode_box.currentData()
        self.browser.settings["theme"] = self.theme_box.currentData()
        self.browser.settings["accent"] = self.accent_box.currentText()
        self.browser.settings["lite_mode"] = self.lite_btn.isChecked()
        self.browser.settings["adblock"] = self.adblock_btn.isChecked()
        self.browser.settings["show_news"] = self.news_btn.isChecked()
        save_json(SETTINGS_FILE, self.browser.settings)
        self.browser.apply_settings()
        self.accept()


class VortexAIWidget(QFrame):
    """Плавающий ИИ-помощник Vortex AI в правом нижнем углу экрана."""

    def __init__(self, browser_window):
        super().__init__(browser_window)
        self.browser = browser_window
        self.ai_core = VortexLocalAI()
        self.setFixedSize(340, 390)
        self.setFrameShape(QFrame.StyledPanel)
        self.init_ui()
        self.hide()

    def t(self, key):
        return t_str(self.browser.settings.get("lang", "ru"), key)

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 12)
        layout.setSpacing(8)

        top = QHBoxLayout()
        icon_lbl = QLabel()
        icon_lbl.setPixmap(get_brand_qpixmap(22))
        self.title_lbl = QLabel(self.t("ai_title"))
        self.title_lbl.setStyleSheet("font-weight: bold; font-size: 14px;")
        close_btn = QPushButton("×")
        close_btn.setFixedSize(26, 26)
        close_btn.clicked.connect(self.hide)
        top.addWidget(icon_lbl)
        top.addWidget(self.title_lbl)
        top.addStretch()
        top.addWidget(close_btn)
        layout.addLayout(top)

        self.chat_view = QTextBrowser()
        self.chat_view.setOpenExternalLinks(False)
        self.chat_view.append("<b>Vortex AI:</b> Готов к работе! Спроси время, пример или команду «найди ...».")
        layout.addWidget(self.chat_view)

        input_row = QHBoxLayout()
        self.input_box = QLineEdit()
        self.input_box.setPlaceholderText(self.t("ai_placeholder"))
        self.input_box.returnPressed.connect(self.send_message)
        send_btn = QPushButton("➤")
        send_btn.setFixedWidth(38)
        send_btn.clicked.connect(self.send_message)
        input_row.addWidget(self.input_box)
        input_row.addWidget(send_btn)
        layout.addLayout(input_row)

    def refresh_labels(self):
        self.title_lbl.setText(self.t("ai_title"))
        self.input_box.setPlaceholderText(self.t("ai_placeholder"))

    def send_message(self):
        msg = self.input_box.text().strip()
        if not msg:
            return
        self.input_box.clear()
        self.chat_view.append(f"<b>Ты:</b> {html.escape(msg)}")
        ans = self.ai_core.reply(msg, self.browser)
        self.chat_view.append(f"<b>Vortex AI:</b> {html.escape(ans)}")


class BrowserWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = load_json(SETTINGS_FILE, DEFAULT_SETTINGS)
        self.shortcuts = load_json(SHORTCUTS_FILE, DEFAULT_SHORTCUTS)
        self.bookmarks = load_json(BOOKMARKS_FILE, DEFAULT_BOOKMARKS)
        self.visit_history = load_json(VISIT_HISTORY_FILE, [])
        self.search_engine = VortexSearchEngine(HISTORY_FILE)
        self.start_pages = []
        self.resize(1220, 780)
        self.setWindowIcon(QIcon(get_brand_qpixmap(64)))

        self.web_profile = QWebEngineProfile("VortexProfile", self)
        self.web_profile.setPersistentStoragePath(PROFILE_DIR)
        self.web_profile.setCachePath(os.path.join(PROFILE_DIR, "cache"))
        self.web_profile.setPersistentCookiesPolicy(QWebEngineProfile.ForcePersistentCookies)
        self.web_profile.setHttpUserAgent(CHROME_USER_AGENT)
        self.web_profile.downloadRequested.connect(self.on_download_requested)

        self.interceptor = VortexAdBlockInterceptor(self)
        self.web_profile.setUrlRequestInterceptor(self.interceptor)

        self.init_ui()
        self.setup_shortcuts()
        self.apply_settings()
        self.add_new_tab()

    def t(self, key):
        return t_str(self.settings.get("lang", "ru"), key)

    def setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+T"), self, activated=lambda: self.add_new_tab())
        QShortcut(QKeySequence("Ctrl+W"), self, activated=lambda: self.close_tab(self.tabs.currentIndex()))
        QShortcut(QKeySequence("Ctrl+L"), self, activated=self.focus_url_bar)
        QShortcut(QKeySequence("F5"), self, activated=lambda: self.current_view().reload() if self.current_view() else None)

    def focus_url_bar(self):
        self.url_bar.setFocus()
        self.url_bar.selectAll()

    def on_download_requested(self, download):
        suggested = os.path.join(DOWNLOADS_DIR, os.path.basename(download.path()) or "download.bin")
        target, _ = QFileDialog.getSaveFileName(self, self.t("save_file"), suggested)
        if not target:
            download.cancel()
            return
        download.setPath(target)
        download.finished.connect(
            lambda p=target: QMessageBox.information(self, APP_NAME, f"{self.t('download_done')}{p}")
        )
        download.accept()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(6, 6, 6, 6)
        main_layout.setSpacing(6)

        nav = QHBoxLayout()
        self.back_btn = QPushButton()
        self.back_btn.clicked.connect(lambda: self.current_view().back() if self.current_view() else None)

        self.forward_btn = QPushButton()
        self.forward_btn.clicked.connect(lambda: self.current_view().forward() if self.current_view() else None)

        self.reload_btn = QPushButton()
        self.reload_btn.clicked.connect(lambda: self.current_view().reload() if self.current_view() else None)

        self.home_btn = QPushButton()
        self.home_btn.clicked.connect(self.go_home)

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.navigate_to_url_bar)

        self.completer_model = QStringListModel()
        self.url_completer = QCompleter(self.completer_model, self)
        self.url_completer.setCaseSensitivity(Qt.CaseInsensitive)
        self.url_completer.setFilterMode(Qt.MatchContains)
        self.url_bar.setCompleter(self.url_completer)

        self.bookmark_btn = QPushButton("★")
        self.bookmark_btn.setFixedWidth(36)
        self.bookmark_btn.clicked.connect(self.show_bookmarks_menu)

        self.history_btn = QPushButton("🕘")
        self.history_btn.setFixedWidth(36)
        self.history_btn.clicked.connect(self.show_history_menu)

        self.lite_quick_btn = QPushButton("⚡")
        self.lite_quick_btn.setFixedWidth(36)
        self.lite_quick_btn.setCheckable(True)
        self.lite_quick_btn.clicked.connect(self.toggle_lite_quick)

        self.ext_btn = QPushButton("🌐")
        self.ext_btn.setFixedWidth(36)
        self.ext_btn.clicked.connect(self.open_in_external_browser)

        self.new_tab_btn = QPushButton("+")
        self.new_tab_btn.setFixedWidth(36)
        self.new_tab_btn.clicked.connect(lambda: self.add_new_tab())

        nav.addWidget(self.back_btn)
        nav.addWidget(self.forward_btn)
        nav.addWidget(self.reload_btn)
        nav.addWidget(self.home_btn)
        nav.addWidget(self.url_bar)
        nav.addWidget(self.bookmark_btn)
        nav.addWidget(self.history_btn)
        nav.addWidget(self.lite_quick_btn)
        nav.addWidget(self.ext_btn)
        nav.addWidget(self.new_tab_btn)
        main_layout.addLayout(nav)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.on_tab_changed)
        main_layout.addWidget(self.tabs)

        self.ai_panel = VortexAIWidget(self)
        self.ai_toggle_btn = QPushButton("⚡ Vortex AI", self)
        self.ai_toggle_btn.setFixedSize(124, 38)
        self.ai_toggle_btn.clicked.connect(self.toggle_ai_panel)
        self.reposition_ai_widgets()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.reposition_ai_widgets()

    def reposition_ai_widgets(self):
        margin = 18
        btn_x = self.width() - self.ai_toggle_btn.width() - margin
        btn_y = self.height() - self.ai_toggle_btn.height() - margin
        self.ai_toggle_btn.move(max(10, btn_x), max(10, btn_y))

        panel_x = self.width() - self.ai_panel.width() - margin
        panel_y = btn_y - self.ai_panel.height() - 10
        self.ai_panel.move(max(10, panel_x), max(10, panel_y))
        self.ai_panel.raise_()
        self.ai_toggle_btn.raise_()

    def toggle_ai_panel(self):
        if self.ai_panel.isVisible():
            self.ai_panel.hide()
        else:
            self.ai_panel.show()
            self.reposition_ai_widgets()

    def update_completer_suggestions(self):
        items = set()
        for sc in self.shortcuts:
            items.add(sc["url"])
        for bm in self.bookmarks:
            items.add(bm["url"])
        for hq in self.search_engine.get_history():
            items.add(hq)
        for vh in self.visit_history:
            items.add(vh)
        self.completer_model.setStringList(sorted(items))

    def record_visit(self, url):
        if not url or url.startswith(("about:", "data:")):
            return
        if url in self.visit_history:
            self.visit_history.remove(url)
        self.visit_history.insert(0, url)
        self.visit_history = self.visit_history[:40]
        save_json(VISIT_HISTORY_FILE, self.visit_history)
        self.update_completer_suggestions()

    def show_bookmarks_menu(self):
        menu = QMenu(self)
        view = self.current_view()
        if view:
            cur_url = view.url().toString()
            if cur_url and not cur_url.startswith(("about:", "data:")):
                add_act = menu.addAction(f"+ {self.t('bookmarks')}: {view.title()[:24]}")
                add_act.triggered.connect(lambda: self.add_current_bookmark(view.title(), cur_url))
                menu.addSeparator()
        for bm in self.bookmarks:
            act = menu.addAction(f"★ {bm['title']}")
            act.triggered.connect(lambda _, u=bm["url"]: self.open_url(u))
        menu.exec_(self.bookmark_btn.mapToGlobal(self.bookmark_btn.rect().bottomLeft()))

    def add_current_bookmark(self, title, url):
        if not any(b["url"] == url for b in self.bookmarks):
            self.bookmarks.append({"title": title or get_domain(url), "url": url})
            save_json(BOOKMARKS_FILE, self.bookmarks)
            self.update_completer_suggestions()
        QMessageBox.information(self, APP_NAME, self.t("add_bookmark"))

    def show_history_menu(self):
        menu = QMenu(self)
        for u in self.visit_history[:12]:
            act = menu.addAction(u[:55])
            act.triggered.connect(lambda _, link=u: self.open_url(link))
        if self.visit_history:
            menu.addSeparator()
            clr = menu.addAction(self.t("clear_history"))
            clr.triggered.connect(self.clear_visit_history)
        menu.exec_(self.history_btn.mapToGlobal(self.history_btn.rect().bottomLeft()))

    def clear_visit_history(self):
        self.visit_history = []
        save_json(VISIT_HISTORY_FILE, [])
        save_json(HISTORY_FILE, [])
        self.update_completer_suggestions()

    def toggle_lite_quick(self, checked):
        self.settings["lite_mode"] = checked
        save_json(SETTINGS_FILE, self.settings)
        self.apply_settings()

    def open_in_external_browser(self):
        view = self.current_view()
        url = view.url().toString() if view else self.url_bar.text().strip()
        if url and not url.startswith(("about:", "data:")):
            webbrowser.open(normalize_url(url))

    def set_language(self, lang_code):
        self.settings["lang"] = lang_code
        save_json(SETTINGS_FILE, self.settings)
        self.apply_settings()

    def apply_settings(self):
        lang = self.settings.get("lang", "ru")
        direction = Qt.RightToLeft if lang == "ar" else Qt.LeftToRight
        QApplication.instance().setLayoutDirection(direction)

        is_dark = self.settings.get("theme", "dark") == "dark"
        accent = ACCENT_COLORS.get(self.settings.get("accent", "Sky Blue"), "#38bdf8")
        bg = "#1e2430" if is_dark else "#f1f5f9"
        panel = "#283040" if is_dark else "#ffffff"
        fg = "#e6edf7" if is_dark else "#0f172a"
        border = "#3d4a63" if is_dark else "#cbd5e1"

        self.setStyleSheet(f"""
            QMainWindow, QWidget, QDialog {{
                background-color: {bg};
                color: {fg};
                font-family: 'Segoe UI', Arial, sans-serif;
            }}
            QLineEdit, QTextBrowser {{
                background-color: {panel};
                color: {fg};
                border: 1px solid {border};
                border-radius: 8px;
                padding: 6px 12px;
                font-size: 13px;
            }}
            QLineEdit:focus {{
                border: 1px solid {accent};
            }}
            QPushButton {{
                background-color: {panel};
                color: {fg};
                border: 1px solid {border};
                border-radius: 8px;
                padding: 6px 12px;
            }}
            QPushButton:hover {{
                border: 1px solid {accent};
            }}
            QPushButton:checked {{
                border: 1px solid {accent};
                color: {accent};
                font-weight: bold;
            }}
            QComboBox {{
                background-color: {panel};
                color: {fg};
                border: 1px solid {border};
                border-radius: 8px;
                padding: 5px 10px;
            }}
            QTabBar::tab {{
                background: {panel};
                color: {fg};
                padding: 7px 14px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 2px;
            }}
            QTabBar::tab:selected {{
                border-bottom: 2px solid {accent};
                font-weight: bold;
            }}
        """)

        self.ai_panel.setStyleSheet(
            f"QFrame {{ background-color: {panel}; border: 2px solid {accent}; border-radius: 14px; }}"
        )
        self.ai_toggle_btn.setStyleSheet(
            f"background-color: {panel}; color: {accent}; border: 2px solid {accent}; "
            f"border-radius: 18px; font-weight: bold;"
        )
        self.ai_panel.refresh_labels()

        self.setWindowTitle(f"{APP_NAME} v{VERSION} ({LANGUAGES.get(lang, 'RU')})")
        self.back_btn.setText(f"← {self.t('back')}")
        self.forward_btn.setText(f"{self.t('forward')} →")
        self.reload_btn.setText(f"↻ {self.t('reload')}")
        self.home_btn.setText(f"🏠 {self.t('home')}")
        self.url_bar.setPlaceholderText(self.t("url_placeholder"))
        self.bookmark_btn.setToolTip(self.t("bookmarks"))
        self.history_btn.setToolTip(self.t("history"))
        self.lite_quick_btn.setToolTip(self.t("lite_mode"))
        self.ext_btn.setToolTip(self.t("open_external"))

        lite = bool(self.settings.get("lite_mode", False))
        self.lite_quick_btn.setChecked(lite)
        for i in range(self.tabs.count()):
            w = self.tabs.widget(i)
            if isinstance(w, QWebEngineView):
                w.settings().setAttribute(QWebEngineSettings.AutoLoadImages, not lite)
                w.settings().setAttribute(QWebEngineSettings.PluginsEnabled, not lite)

        self.update_completer_suggestions()
        self.refresh_all_start_pages()

    def refresh_all_start_pages(self):
        alive = []
        for sp in self.start_pages:
            try:
                sp.refresh_ui()
                alive.append(sp)
            except RuntimeError:
                pass
        self.start_pages = alive

    def open_settings(self):
        dlg = SettingsDialog(self)
        dlg.exec_()

    def create_web_view(self):
        view = QWebEngineView()
        page = QWebEnginePage(self.web_profile, view)
        view.setPage(page)
        lite = bool(self.settings.get("lite_mode", False))
        view.settings().setAttribute(QWebEngineSettings.AutoLoadImages, not lite)
        view.settings().setAttribute(QWebEngineSettings.PluginsEnabled, not lite)
        view.settings().setAttribute(QWebEngineSettings.LocalStorageEnabled, True)
        view.loadFinished.connect(lambda ok, v=view: self._inject_logo_on_view(ok, v))
        return view

    def _inject_logo_on_view(self, ok, view):
        if not ok:
            return
        try:
            view.page().runJavaScript(build_logo_override_js(get_brand_logo_data_uri()))
        except Exception:
            pass

    def add_new_tab(self, url=None, html_content=None, title=None):
        if html_content is not None:
            view = self.create_web_view()
            view.setHtml(html_content)
            view.titleChanged.connect(lambda t, v=view: self.on_title_changed(t, v))
            idx = self.tabs.addTab(view, title or self.t("new_tab"))
            self.tabs.setCurrentIndex(idx)
        elif url:
            view = self.create_web_view()
            view.setUrl(QUrl(url))
            view.urlChanged.connect(lambda qurl, v=view: self.on_url_changed(qurl, v))
            view.titleChanged.connect(lambda t, v=view: self.on_title_changed(t, v))
            idx = self.tabs.addTab(view, title or self.t("new_tab"))
            self.tabs.setCurrentIndex(idx)
        else:
            sp = StartPage(self)
            self.start_pages.append(sp)
            idx = self.tabs.addTab(sp, self.t("new_tab"))
            self.tabs.setCurrentIndex(idx)

    def go_home(self):
        idx = self.tabs.currentIndex()
        if idx >= 0:
            sp = StartPage(self)
            self.start_pages.append(sp)
            old = self.tabs.widget(idx)
            self.tabs.insertTab(idx, sp, self.t("new_tab"))
            self.tabs.setCurrentIndex(idx)
            self.tabs.removeTab(idx + 1)
            if old:
                old.deleteLater()
            self.url_bar.clear()

    def current_view(self):
        w = self.tabs.currentWidget()
        return w if isinstance(w, QWebEngineView) else None

    def open_url(self, url):
        idx = self.tabs.currentIndex()
        view = self.create_web_view()
        view.urlChanged.connect(lambda qurl, v=view: self.on_url_changed(qurl, v))
        view.titleChanged.connect(lambda t, v=view: self.on_title_changed(t, v))
        view.setUrl(QUrl(url))
        if idx >= 0:
            old = self.tabs.widget(idx)
            self.tabs.insertTab(idx, view, url[:20])
            self.tabs.setCurrentIndex(idx)
            self.tabs.removeTab(idx + 1)
            if old:
                old.deleteLater()
        else:
            self.add_new_tab(url=url)

    def navigate_to_url_bar(self):
        raw = self.url_bar.text().strip()
        if not raw:
            return
        if is_url_input(raw):
            self.open_url(normalize_url(raw))
            return

        mode = self.settings.get("search_mode", "VortexEngine")
        if mode == "VortexEngine":
            is_dark = self.settings.get("theme", "dark") == "dark"
            accent = ACCENT_COLORS.get(self.settings.get("accent", "Sky Blue"), "#38bdf8")
            lang = self.settings.get("lang", "ru")
            page_html = self.search_engine.render_html(raw, accent, is_dark, lang=lang)
            self.update_completer_suggestions()
            idx = self.tabs.currentIndex()
            view = self.create_web_view()
            view.setHtml(page_html)
            view.titleChanged.connect(lambda t, v=view: self.on_title_changed(t, v))
            if idx >= 0:
                old = self.tabs.widget(idx)
                self.tabs.insertTab(idx, view, raw[:20])
                self.tabs.setCurrentIndex(idx)
                self.tabs.removeTab(idx + 1)
                if old:
                    old.deleteLater()
            else:
                self.add_new_tab(html_content=page_html, title=raw[:20])
        else:
            base = EXTERNAL_SEARCH_URLS.get(mode, "https://www.google.com/search?q=")
            self.open_url(base + quote_plus(raw))

    def on_url_changed(self, qurl, view):
        s = qurl.toString()
        if s and s != "about:blank":
            self.record_visit(s)
            if view == self.current_view():
                self.url_bar.setText(s)

    def on_title_changed(self, title, view):
        idx = self.tabs.indexOf(view)
        if idx >= 0 and title:
            self.tabs.setTabText(idx, title[:22])

    def on_tab_changed(self, idx):
        if idx < 0:
            return
        w = self.tabs.widget(idx)
        if isinstance(w, QWebEngineView):
            s = w.url().toString()
            self.url_bar.setText("" if s == "about:blank" else s)
        else:
            self.url_bar.clear()

    def close_tab(self, idx):
        if self.tabs.count() <= 1:
            self.go_home()
            return
        w = self.tabs.widget(idx)
        self.tabs.removeTab(idx)
        if w:
            w.deleteLater()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BrowserWindow()
    window.show()
    sys.exit(app.exec_())