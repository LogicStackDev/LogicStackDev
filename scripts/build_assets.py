#!/usr/bin/env python3
"""Build the LogicStackDev GitHub profile artwork.

The design follows https://logicstacks.ru/: warm graphite, copper/amber accents,
soft-UI surfaces and a bento layout. No third-party Python packages are needed.

    python scripts/build_assets.py            # rebuild from scripts/stats.json
    python scripts/build_assets.py --fetch    # refresh GitHub numbers first
    python scripts/build_assets.py --only stats
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import os
import re
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ICON_DIR = ROOT / "scripts" / "icons"
SCREEN_DIR = ROOT / "scripts" / "screens"
STATS_FILE = ROOT / "scripts" / "stats.json"
DEFAULT_USER = "LogicStackDev"

SANS = "'Manrope','Golos Text','Segoe UI',Arial,sans-serif"
MONO = "'JetBrains Mono','Cascadia Mono',Consolas,monospace"

THEMES = {
    "dark": {
        "bg": "#1B1D20",
        "bg_soft": "#1E2125",
        "bg_pressed": "#17191C",
        "ink": "#ECEEF2",
        "muted": "#A7ADB6",
        "subtle": "#838A93",
        "accent": "#D89A3F",
        "accent_deep": "#E7B468",
        "accent_bright": "#E5AE5C",
        "accent_soft": "#D89A3F",
        "on_accent": "#1A140C",
        "ok": "#6DB887",
        "warn": "#D99A3F",
        "err": "#D46354",
        "line": "#343942",
        "line_strong": "#47505C",
        "card": "#22252A",
        "card2": "#1D2024",
        "card_border": "#333840",
        "tile": "#25292E",
        "tile2": "#1E2125",
        "tile_border": "#363C45",
        "chip": "#17191C",
        "chip_border": "#363C45",
        "grid": "#FFFFFF",
        "grid_opacity": "0.035",
        "glow_a": "0.17",
        "glow_b": "0.09",
        "term_bg": "#181B1F",
        "term_bg2": "#111316",
        "term_border": "#333840",
        "term_text": "#ECEEF2",
        "term_muted": "#A7ADB6",
        "term_dim": "#737C88",
        "term_prompt": "#E5AE5C",
        "term_ok": "#78C08E",
        "shadow": "#000000",
        "shadow_opacity": "0.52",
        "mark": "#262A30",
        "mark2": "#17191C",
    },
    "light": {
        "bg": "#E4E6E8",
        "bg_soft": "#E6E8EA",
        "bg_pressed": "#DADDE0",
        "ink": "#2A2E33",
        "muted": "#565C63",
        "subtle": "#6E747B",
        "accent": "#A45C29",
        "accent_deep": "#7C451D",
        "accent_bright": "#C67A38",
        "accent_soft": "#A45C29",
        "on_accent": "#FFF9F4",
        "ok": "#3F7A54",
        "warn": "#A9731F",
        "err": "#B0453A",
        "line": "rgba(42,46,51,0.13)",
        "line_strong": "rgba(42,46,51,0.23)",
        "card": "#EDF0F2",
        "card2": "#DEE1E4",
        "card_border": "#F3F5F6",
        "tile": "#EEF0F2",
        "tile2": "#DDE0E3",
        "tile_border": "#F4F6F7",
        "chip": "#DDE0E3",
        "chip_border": "#C9CED3",
        "grid": "#2A2E33",
        "grid_opacity": "0.035",
        "glow_a": "0.13",
        "glow_b": "0.09",
        "term_bg": "#202328",
        "term_bg2": "#15171A",
        "term_border": "#343840",
        "term_text": "#F1F3F5",
        "term_muted": "#B2B8C1",
        "term_dim": "#7F8894",
        "term_prompt": "#E5AE5C",
        "term_ok": "#7FC495",
        "shadow": "#717A86",
        "shadow_opacity": "0.38",
        "mark": "#2A2E33",
        "mark2": "#17191C",
    },
}

PROJECTS = [
    {
        "slug": "camera",
        "label": "PYTHON · FASTAPI · REST · PYTEST",
        "title": "Camera-Monitoring-API",
        "desc": "Мониторинг камер Macroscop: асинхронный опрос, health-метрики и стресс-тест.",
        "url": "https://github.com/LogicStackDev/Camera-Monitoring-API",
        "icon": "camera",
        "accent": 0,
    },
    {
        "slug": "reboot",
        "label": "PYTHON · WINDOWS · POWERSHELL",
        "title": "RebootAppScript",
        "desc": "Супервизор приложений: перезапуск по расписанию, автозапуск и логи с ротацией.",
        "url": "https://github.com/LogicStackDev/RebootAppScript",
        "icon": "reboot",
        "accent": 1,
    },
    {
        "slug": "beton",
        "label": "C# · WINFORMS · EF CORE · SQL SERVER",
        "title": "Beton",
        "desc": "Настольная система учёта заказов и склада для Windows.",
        "url": "https://github.com/LogicStackDev/Beton",
        "icon": "desktop",
        "accent": 2,
    },
    {
        "slug": "diplom",
        "label": "PYTHON · DJANGO · DOCKER",
        "title": "Diplom",
        "desc": "Учебный интернет-магазин: каталог, корзина, купоны, заказы и уведомления.",
        "url": "https://github.com/LogicStackDev/Diplom",
        "icon": "cart",
        "accent": 3,
    },
]

WORKS = [
    {
        "slug": "rrs",
        "kicker": "ВЕБ-ПРОЕКТ · DJANGO",
        "title": "РРС — производственный сайт",
        "desc": [
            "Корпоративный сайт ремонтного предприятия: услуги, галерея,",
            "новости, личный кабинет и интеграция с Bitrix24.",
        ],
        "chips": ["Django 6", "PostgreSQL", "Celery + Redis", "Bitrix24"],
        "url": "logicstacks.ru/rrsproject",
        "href": "https://logicstacks.ru/rrsproject/",
        "index": "01",
    },
    {
        "slug": "car",
        "kicker": "ДЕМО-ПРОЕКТ · NEXT.JS",
        "title": "Carrozzeria — автомобильное ателье",
        "desc": [
            "Демо-сайт автоателье: автосалон, детейлинг и автозвук.",
            "Тёмная премиальная эстетика и адаптивная вёрстка.",
        ],
        "chips": ["Next.js", "Автосалон", "Детейлинг", "Автозвук"],
        "url": "logicstacks.ru/carproject",
        "href": "https://logicstacks.ru/carproject/",
        "index": "02",
    },
]

ICON_ACCENTS = {
    "dark": ["#E5AE5C", "#DB9A55", "#D5845C", "#E3B867"],
    "light": ["#A45C29", "#A8582B", "#9A563D", "#9B6A22"],
}

STACK = [
    ("python", "Python"),
    ("fastapi", "FastAPI"),
    ("django", "Django"),
    ("postgresql", "PostgreSQL"),
    ("redis", "Redis"),
    ("celery", "Celery"),
    ("docker", "Docker"),
    ("javascript", "JavaScript"),
    ("react", "React"),
    ("telegram", "Telegram API"),
    ("git", "Git"),
    ("linux", "Linux"),
    ("go", "Go"),
    ("dotnet", "C# / .NET"),
]

LANG_META = {
    "dark": {
        "Python": "#E5AE5C",
        "C#": "#D89A3F",
        "Web": "#C47A52",
        "Scripts": "#BFA77A",
        "Go": "#6DB887",
        "Other": "#7B8490",
    },
    "light": {
        "Python": "#A45C29",
        "C#": "#BD7438",
        "Web": "#B87655",
        "Scripts": "#987A48",
        "Go": "#3F7A54",
        "Other": "#737C87",
    },
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def filters(t: dict, theme: str) -> str:
    """Reusable soft-UI shadows."""
    if theme == "dark":
        return f'''
  <filter id="raised" x="-14%" y="-18%" width="128%" height="146%" color-interpolation-filters="sRGB">
    <feDropShadow dx="9" dy="11" stdDeviation="10" flood-color="#000000" flood-opacity="0.52"/>
    <feDropShadow dx="-4" dy="-4" stdDeviation="7" flood-color="#FFFFFF" flood-opacity="0.05"/>
  </filter>
  <filter id="raisedSm" x="-20%" y="-24%" width="140%" height="158%" color-interpolation-filters="sRGB">
    <feDropShadow dx="5" dy="7" stdDeviation="6" flood-color="#000000" flood-opacity="0.52"/>
    <feDropShadow dx="-3" dy="-3" stdDeviation="5" flood-color="#FFFFFF" flood-opacity="0.045"/>
  </filter>'''
    return f'''
  <filter id="raised" x="-14%" y="-18%" width="128%" height="146%" color-interpolation-filters="sRGB">
    <feDropShadow dx="9" dy="11" stdDeviation="10" flood-color="#77818E" flood-opacity="0.36"/>
    <feDropShadow dx="-5" dy="-5" stdDeviation="7" flood-color="#FFFFFF" flood-opacity="0.88"/>
  </filter>
  <filter id="raisedSm" x="-20%" y="-24%" width="140%" height="158%" color-interpolation-filters="sRGB">
    <feDropShadow dx="5" dy="7" stdDeviation="6" flood-color="#77818E" flood-opacity="0.33"/>
    <feDropShadow dx="-3" dy="-3" stdDeviation="5" flood-color="#FFFFFF" flood-opacity="0.9"/>
  </filter>'''


def art_defs(t: dict, theme: str) -> str:
    return f'''<defs>
  <linearGradient id="cardgrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t["card"]}"/>
    <stop offset="1" stop-color="{t["card2"]}"/>
  </linearGradient>
  <linearGradient id="tilegrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t["tile"]}"/>
    <stop offset="1" stop-color="{t["tile2"]}"/>
  </linearGradient>
  <linearGradient id="accentgrad" x1="0" y1="0" x2="1" y2="0.4">
    <stop offset="0" stop-color="{t["accent_bright"]}"/>
    <stop offset="1" stop-color="{t["accent"]}"/>
  </linearGradient>
  <linearGradient id="termgrad" x1="0" y1="0" x2="0.7" y2="1">
    <stop offset="0" stop-color="{t["term_bg"]}"/>
    <stop offset="1" stop-color="{t["term_bg2"]}"/>
  </linearGradient>
  <radialGradient id="glowA" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{t["accent_bright"]}" stop-opacity="{t["glow_a"]}"/>
    <stop offset="1" stop-color="{t["accent_bright"]}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="glowB" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{t["muted"]}" stop-opacity="{t["glow_b"]}"/>
    <stop offset="1" stop-color="{t["muted"]}" stop-opacity="0"/>
  </radialGradient>
  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="1.25" fill="{t["grid"]}"/>
  </pattern>
  {filters(t, theme)}
</defs>'''


_ICON_CACHE: dict[str, str] = {}


def icon_inline(name: str, x: float, y: float, size: float) -> str:
    """Inline a local SVG icon so the artwork stays self-contained."""
    if name not in _ICON_CACHE:
        _ICON_CACHE[name] = (ICON_DIR / f"{name}.svg").read_text(encoding="utf-8")
    raw = _ICON_CACHE[name]
    raw = re.sub(r"<title>.*?</title>", "", raw, flags=re.S)
    vb = re.search(r'viewBox="([\d.\s-]+)"', raw)
    if not vb:
        raise ValueError(f"{name}: no viewBox")
    parts = [float(v) for v in vb.group(1).split()]
    scale = size / parts[2]
    inner = re.search(r"<svg\b[^>]*>(.*)</svg>\s*$", raw, flags=re.S)
    if not inner:
        raise ValueError(f"{name}: malformed SVG")
    root = re.search(r"<svg\b[^>]*>", raw, flags=re.S)
    fill = re.search(r'\bfill="([^"]+)"', root.group(0)) if root else None
    fill_attr = f' fill="{fill.group(1)}"' if fill else ""
    return (
        f'<g transform="translate({x:.2f} {y:.2f}) scale({scale:.6f})"{fill_attr}>'
        f'{inner.group(1)}</g>'
    )


def pill(x: float, y: float, label: str, t: dict, *, accent: bool = False, height: int = 34) -> tuple[str, float]:
    width = 28 + len(label) * 7.16
    if accent:
        bg = "url(#accentgrad)"
        stroke = "none"
        color = t["on_accent"]
    else:
        bg = t["chip"]
        stroke = t["chip_border"]
        color = t["ink"]
    return (
        f'<rect x="{x:.1f}" y="{y}" width="{width:.1f}" height="{height}" rx="{height / 2:.1f}" '
        f'fill="{bg}" stroke="{stroke}" stroke-width="1"/>'
        f'<text x="{x + width / 2:.1f}" y="{y + height / 2 + 4.7:.1f}" text-anchor="middle" '
        f'font-family="{SANS}" font-size="13" font-weight="650" fill="{color}">{esc(label)}</text>',
        width,
    )


def hero_svg(t: dict, theme: str) -> str:
    mark = f'''
  <g filter="url(#raisedSm)">
    <rect x="62" y="52" width="64" height="64" rx="19" fill="url(#markgrad)" stroke="{t["accent"]}" stroke-opacity="0.58" stroke-width="1.2"/>
  </g>
  <path d="M82 100 L68 84 L82 68" fill="none" stroke="{t["accent_bright"]}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M106 68 L120 84 L106 100" fill="none" stroke="{t["accent_bright"]}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="94" cy="84" r="3.8" fill="{t["on_accent"]}"/>
'''
    chips = ""
    cx = 62.0
    for i, (label, accent) in enumerate([("logicstacks.ru ↗", True), ("@LogicStackDev", False), ("Москва", False)]):
        markup, width = pill(cx, 397, label, t, accent=accent, height=36)
        chips += markup
        cx += width + 9

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="480" viewBox="0 0 1200 480" role="img" aria-labelledby="title desc">
<title id="title">LogicStackDev — Михаил Сергеев, Python-разработчик</title>
<desc id="desc">Пишу код, который приносит результат. Backend, сайты, Telegram-боты и интеграции. LogicStack's, logicstacks.ru.</desc>
<style>
  .blink {{ animation: blink 1.15s steps(1,end) infinite; }}
  @keyframes blink {{ 0%,48% {{ opacity: 1; }} 50%,100% {{ opacity: 0; }} }}
  .breathe {{ animation: breathe 8s ease-in-out infinite; }}
  @keyframes breathe {{ 0%,100% {{ opacity: .72; }} 50% {{ opacity: 1; }} }}
  @media (prefers-reduced-motion: reduce) {{ .blink,.breathe {{ animation: none; }} }}
</style>
{art_defs(t, theme)}
<defs>
  <linearGradient id="markgrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t["mark"]}"/>
    <stop offset="1" stop-color="{t["mark2"]}"/>
  </linearGradient>
  <clipPath id="frame"><rect width="1200" height="480" rx="34"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  <rect width="1200" height="480" fill="{t["bg"]}"/>
  <rect x="600" width="600" height="480" fill="url(#dots)" opacity="{t["grid_opacity"]}"/>
  <circle class="breathe" cx="1010" cy="30" r="390" fill="url(#glowA)"/>
  <circle cx="10" cy="500" r="300" fill="url(#glowB)"/>
  <path d="M1138 405 V436 H1107" fill="none" stroke="{t["accent"]}" stroke-width="2" opacity="0.35" stroke-linecap="round"/>
  <path d="M38 52 V32 H58" fill="none" stroke="{t["accent"]}" stroke-width="2" opacity="0.42" stroke-linecap="round"/>

  {mark}
  <text x="143" y="91" font-family="{SANS}" font-size="31" font-weight="800" letter-spacing="-0.6"><tspan fill="{t["ink"]}">Logic</tspan><tspan fill="{t["accent"]}">StackDev</tspan></text>
  <text x="144" y="114" font-family="{MONO}" font-size="10.4" font-weight="600" letter-spacing="1.5" fill="{t["subtle"]}">LOGICSTACK'S · PYTHON · BACKEND</text>

  <rect x="62" y="137" width="224" height="32" rx="16" fill="{t["ok"]}" fill-opacity="0.10" stroke="{t["ok"]}" stroke-opacity="0.38"/>
  <circle cx="81" cy="153" r="4" fill="{t["ok"]}"><animate attributeName="opacity" values="1;0.35;1" dur="2.8s" repeatCount="indefinite"/></circle>
  <text x="95" y="157.5" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="1.25" fill="{t["ok"]}">ОТКРЫТ К ПРОЕКТАМ</text>

  <text x="59" y="229" font-family="{SANS}" font-size="56" font-weight="800" letter-spacing="-1.8" fill="{t["ink"]}">Пишу код, который</text>
  <text x="59" y="295" font-family="{SANS}" font-size="56" font-weight="800" letter-spacing="-1.8" fill="url(#accentgrad)">приносит результат.</text>

  <text x="62" y="337" font-family="{SANS}" font-size="17.2" fill="{t["muted"]}">Проектирую backend, сайты и Telegram-ботов. Связываю</text>
  <text x="62" y="362" font-family="{SANS}" font-size="17.2" fill="{t["muted"]}">сервисы в единую систему — от идеи до запуска.</text>
  {chips}

  <g>
    <rect x="699" y="74" width="452" height="356" rx="24" fill="{t["shadow"]}" opacity="0.22" filter="url(#raised)"/>
    <rect x="690" y="64" width="452" height="356" rx="24" fill="url(#termgrad)" stroke="{t["term_border"]}" stroke-width="1.2"/>
    <circle cx="718" cy="90" r="4.5" fill="#D56B5A" opacity="0.9"/>
    <circle cx="735" cy="90" r="4.5" fill="#D89A3F" opacity="0.92"/>
    <circle cx="752" cy="90" r="4.5" fill="#62AA7A" opacity="0.92"/>
    <text x="916" y="94" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{t["term_dim"]}">logicstackdev — server log</text>
    <circle cx="1118" cy="90" r="3.4" fill="{t["term_ok"]}"/>
    <line x1="690" y1="112" x2="1142" y2="112" stroke="{t["term_border"]}" stroke-width="1"/>

    <text x="716" y="148" font-family="{MONO}" font-size="13.2"><tspan fill="{t["term_prompt"]}">$</tspan><tspan dx="8" fill="{t["term_text"]}">logicstackdev --whoami</tspan></text>
    <text x="730" y="175" font-family="{MONO}" font-size="13.2" font-weight="600" fill="{t["term_ok"]}">mikhail@logicstackdev</text>
    <text x="730" y="201" font-family="{MONO}" font-size="13.2" fill="{t["term_muted"]}">role    python · backend · automation</text>
    <text x="730" y="226" font-family="{MONO}" font-size="13.2" fill="{t["term_muted"]}">stack   fastapi · django · postgresql</text>
    <text x="716" y="272" font-family="{MONO}" font-size="13.2"><tspan fill="{t["term_prompt"]}">$</tspan><tspan dx="8" fill="{t["term_text"]}">./build --from-idea-to-launch</tspan></text>
    <text x="730" y="300" font-family="{MONO}" font-size="13.2" fill="{t["term_ok"]}">[ok] 15+ проектов сдано в срок</text>
    <text x="730" y="326" font-family="{MONO}" font-size="13.2" fill="{t["term_ok"]}">[ok] web · bots · backend · integrations</text>
    <text x="716" y="374" font-family="{MONO}" font-size="13.2" fill="{t["term_prompt"]}">$</text>
    <rect class="blink" x="735" y="361" width="8" height="16" rx="1.5" fill="{t["term_prompt"]}"/>
    <text x="1120" y="398" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="{t["term_dim"]}">main.py · deploy · online</text>
  </g>

  <rect x="0" y="0" width="1200" height="480" rx="34" fill="none" stroke="{t["line"]}" stroke-width="1.2"/>
</g>
</svg>
'''


def service_glyph(kind: str, cx: float, cy: float, color: str) -> str:
    common = f'fill="none" stroke="{color}" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "server":
        return (
            f'<g transform="translate({cx} {cy})" {common}>'
            '<rect x="-14" y="-15" width="28" height="9" rx="3"/>'
            '<rect x="-14" y="-3" width="28" height="9" rx="3"/>'
            '<rect x="-14" y="9" width="28" height="9" rx="3"/>'
            f'<circle cx="-8.5" cy="-10.5" r="1.2" fill="{color}" stroke="none"/>'
            f'<circle cx="-8.5" cy="1.5" r="1.2" fill="{color}" stroke="none"/>'
            f'<circle cx="-8.5" cy="13.5" r="1.2" fill="{color}" stroke="none"/>'
            '<path d="M-1 -10.5 H8 M-1 1.5 H8 M-1 13.5 H8" stroke-opacity="0.7"/>'
            '</g>'
        )
    if kind == "web":
        return (
            f'<g transform="translate({cx} {cy})" {common}>'
            '<rect x="-15" y="-14" width="30" height="28" rx="5"/>'
            '<path d="M-15 -6 H15"/>'
            f'<circle cx="-10" cy="-10" r="1" fill="{color}" stroke="none"/>'
            f'<circle cx="-6" cy="-10" r="1" fill="{color}" stroke="none"/>'
            '<path d="M-5 1 L-10 5 L-5 9 M5 1 L10 5 L5 9 M2 0 L-2 10"/>'
            '</g>'
        )
    # integration / automation
    return (
        f'<g transform="translate({cx} {cy})" {common}>'
        f'<circle cx="-11" cy="-9" r="4.3" fill="{color}" fill-opacity="0.16"/>'
        f'<circle cx="11" cy="-9" r="4.3" fill="{color}" fill-opacity="0.16"/>'
        f'<circle cx="0" cy="11" r="4.3" fill="{color}" fill-opacity="0.16"/>'
        '<path d="M-7 -8 H7 M-9 -5 L-2 8 M9 -5 L2 8"/>'
        '<path d="M-8 2 L8 2" stroke-opacity="0.55"/>'
        '</g>'
    )


def bento_card(
    t: dict,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    icon: str,
    label: str,
    title: str,
    lines: list[str],
    tags: list[str],
    large: bool,
    theme: str,
) -> str:
    accent = t["accent_bright"] if theme == "dark" else t["accent"]
    icon_size = 54 if large else 46
    ix = x + (25 if large else 20)
    iy = y + (23 if large else 20)
    tx = ix + icon_size + (17 if large else 12)
    label_y = y + (44 if large else 39)
    title_y = y + (80 if large else 75)
    title_size = 25 if large else 21.5
    desc_y = y + (126 if large else 121)
    line_step = 24 if large else 21.5
    desc_size = 15.5 if large else 14.2
    line_x = x + (25 if large else 20)
    body = ""
    for line in lines:
        body += (
            f'<text x="{line_x}" y="{desc_y}" font-family="{SANS}" font-size="{desc_size}" '
            f'fill="{t["muted"]}">{esc(line)}</text>'
        )
        desc_y += line_step
    cxp = line_x
    chips = ""
    for tag in tags:
        chip, cw = pill(cxp, y + h - 53, tag, t, height=28)
        # Pills in the bento are quieter than the contact pills in the hero.
        chips += chip.replace('font-size="13"', 'font-size="11.5"')
        cxp += cw + 7
    return f'''
  <g filter="url(#raised)">
    <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="25" fill="url(#cardgrad)" stroke="{t["card_border"]}" stroke-width="1.2"/>
  </g>
  <g filter="url(#raisedSm)">
    <rect x="{ix}" y="{iy}" width="{icon_size}" height="{icon_size}" rx="16" fill="url(#tilegrad)" stroke="{t["tile_border"]}" stroke-width="1"/>
  </g>
  {service_glyph(icon, ix + icon_size / 2, iy + icon_size / 2, accent)}
  <text x="{tx}" y="{label_y}" font-family="{MONO}" font-size="{9.8 if large else 9.2}" font-weight="700" letter-spacing="1.35" fill="{accent}">{esc(label)}</text>
  <text x="{tx}" y="{title_y}" font-family="{SANS}" font-size="{title_size}" font-weight="800" letter-spacing="-0.4" fill="{t["ink"]}">{esc(title)}</text>
  {body}
  {chips}
'''


def services_svg(t: dict, theme: str) -> str:
    cards = ""
    cards += bento_card(
        t, 38, 26, 474, 228, icon="server", label="BACKEND / API",
        title="Backend и API",
        lines=["Проектирую сервисы на FastAPI и Django:", "PostgreSQL, Redis, Celery, REST и gRPC."],
        tags=["FastAPI", "Django", "PostgreSQL", "gRPC"], large=True, theme=theme,
    )
    cards += bento_card(
        t, 530, 26, 308, 228, icon="web", label="WEB / TELEGRAM",
        title="Сайты и боты",
        lines=["От лендинга и магазина до", "Telegram-бота с оплатой."],
        tags=["Next.js", "aiogram"], large=False, theme=theme,
    )
    cards += bento_card(
        t, 856, 26, 306, 228, icon="network", label="INTEGRATIONS",
        title="Интеграции",
        lines=["CRM, 1С, оплата, API и", "автоматизация процессов."],
        tags=["Bitrix24", "API"], large=False, theme=theme,
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="280" viewBox="0 0 1200 280" role="img" aria-labelledby="title desc">
<title id="title">Что я делаю</title>
<desc id="desc">Backend и API на FastAPI и Django; сайты и Telegram-боты; интеграции с CRM, 1С, оплатой и API; автоматизация процессов.</desc>
{art_defs(t, theme)}
<defs><clipPath id="frame"><rect width="1200" height="280" rx="32"/></clipPath></defs>
<g clip-path="url(#frame)">
  <rect width="1200" height="280" fill="{t["bg"]}"/>
  <rect width="410" height="280" fill="url(#dots)" opacity="{t["grid_opacity"]}"/>
  <circle cx="18" cy="20" r="260" fill="url(#glowA)"/>
  {cards}
  <rect x="0" y="0" width="1200" height="280" rx="32" fill="none" stroke="{t["line"]}" stroke-width="1.2"/>
</g>
</svg>
'''


def stack_svg(t: dict, theme: str) -> str:
    gap = 12
    margin = 38
    tile_w = (1200 - margin * 2 - gap * 6) / 7
    tile_h = 92
    tiles = ""
    for i, (key, label) in enumerate(STACK):
        col = i % 7
        row = i // 7
        x = margin + col * (tile_w + gap)
        y = 32 + row * (tile_h + gap)
        accent = t["accent_bright"] if theme == "dark" else t["accent"]
        tiles += f'''
  <g filter="url(#raisedSm)">
    <rect x="{x:.2f}" y="{y}" width="{tile_w:.2f}" height="{tile_h}" rx="21" fill="url(#tilegrad)" stroke="{t["tile_border"]}" stroke-width="1.1"/>
  </g>
  <circle cx="{x + tile_w - 15:.2f}" cy="{y + 15}" r="2.3" fill="{t["accent"]}" opacity="0.72"/>
  {icon_inline(key, x + 16, y + 26, 39)}
  <text x="{x + 65:.2f}" y="{y + 54.5}" font-family="{SANS}" font-size="13.3" font-weight="700" letter-spacing="-0.15" fill="{t["ink"]}">{esc(label)}</text>
'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="260" viewBox="0 0 1200 260" role="img" aria-labelledby="title desc">
<title id="title">Стек LogicStackDev</title>
<desc id="desc">Python, FastAPI, Django, PostgreSQL, Redis, Celery, Docker, JavaScript, React, Telegram API, Git, Linux, Go, C# / .NET.</desc>
{art_defs(t, theme)}
<defs>
  <clipPath id="frame"><rect width="1200" height="260" rx="32"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  <rect width="1200" height="260" fill="{t["bg"]}"/>
  <rect x="730" width="470" height="260" fill="url(#dots)" opacity="{t["grid_opacity"]}"/>
  <circle cx="1140" cy="0" r="270" fill="url(#glowA)"/>
  <circle cx="20" cy="270" r="260" fill="url(#glowB)"/>
</g>
{tiles}
<rect x="0.7" y="0.7" width="1198.6" height="258.6" rx="31.3" fill="none" stroke="{t["line"]}" stroke-width="1.2"/>
</svg>
'''


def work_svg(t: dict, theme: str, work: dict) -> str:
    image_data = base64.b64encode((SCREEN_DIR / f"{work['slug']}.jpg").read_bytes()).decode("ascii")
    accent = t["accent_bright"] if theme == "dark" else t["accent"]
    tag_markup = ""
    cx = 494.0
    for tag in work["chips"]:
        chip, width = pill(cx, 188, tag, t, height=30)
        tag_markup += chip.replace('font-size="13"', 'font-size="12"')
        cx += width + 9
    desc = ""
    dy = 140
    for line in work["desc"]:
        desc += (
            f'<text x="494" y="{dy}" font-family="{SANS}" font-size="15.8" '
            f'fill="{t["muted"]}">{esc(line)}</text>'
        )
        dy += 25
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="320" viewBox="0 0 1200 320" role="img" aria-labelledby="title desc">
<title id="title">{esc(work["title"])}</title>
<desc id="desc">{esc(" ".join(work["desc"]))} {esc(" · ".join(work["chips"]))}. {work["href"]}</desc>
{art_defs(t, theme)}
<defs>
  <clipPath id="frame"><rect width="1200" height="320" rx="33"/></clipPath>
  <clipPath id="mockclip"><rect x="26" y="26" width="438" height="268" rx="23"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  <rect width="1200" height="320" fill="{t["bg"]}"/>
  <rect x="760" width="440" height="320" fill="url(#dots)" opacity="{t["grid_opacity"]}"/>
  <circle cx="1180" cy="0" r="310" fill="url(#glowA)"/>
  <circle cx="460" cy="340" r="260" fill="url(#glowB)"/>

  <g filter="url(#raised)">
    <rect x="26" y="26" width="438" height="268" rx="23" fill="{t["bg_soft"]}" stroke="{t["line"]}" stroke-width="1.1"/>
  </g>
  <g clip-path="url(#mockclip)">
    <image x="26" y="60" width="438" height="236" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{image_data}"/>
    <line x1="26" y1="60" x2="464" y2="60" stroke="{t["line"]}" stroke-width="1"/>
  </g>
  <circle cx="48" cy="44" r="4.2" fill="{t["err"]}" opacity="0.8"/>
  <circle cx="62" cy="44" r="4.2" fill="{t["accent"]}" opacity="0.9"/>
  <circle cx="76" cy="44" r="4.2" fill="{t["ok"]}" opacity="0.85"/>
  <rect x="110" y="34" width="270" height="20" rx="8" fill="{t["bg_pressed"]}" opacity="0.78"/>
  <text x="245" y="48" text-anchor="middle" font-family="{MONO}" font-size="9.6" fill="{t["subtle"]}">{esc(work["url"])}</text>
  <rect x="26" y="26" width="438" height="268" rx="23" fill="none" stroke="{t["line_strong"]}" stroke-width="1"/>

  <text x="494" y="56" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.45" fill="{accent}">{esc(work["kicker"])}</text>
  <text x="1160" y="56" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.2" fill="{t["subtle"]}">{esc(work["index"])} / 02</text>
  <text x="492" y="102" font-family="{SANS}" font-size="30" font-weight="800" letter-spacing="-0.7" fill="{t["ink"]}">{esc(work["title"])}</text>
  {desc}
  {tag_markup}
  <line x1="494" y1="243" x2="1160" y2="243" stroke="{t["line"]}" stroke-width="1"/>
  <line x1="494" y1="243" x2="550" y2="243" stroke="{t["accent"]}" stroke-width="1.6" stroke-linecap="round"/>
  <text x="494" y="278" font-family="{MONO}" font-size="14" font-weight="600" fill="{accent}">{esc(work["url"])}</text>
  <text x="1160" y="278" text-anchor="end" font-family="{SANS}" font-size="14.5" font-weight="700" fill="{accent}">смотреть проект  →</text>
  <rect x="0" y="0" width="1200" height="320" rx="33" fill="none" stroke="{t["line"]}" stroke-width="1.2"/>
</g>
</svg>
'''


def project_glyph(kind: str, cx: float, cy: float, color: str, tile: str) -> str:
    common = f'fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "camera":
        return (
            f'<g transform="translate({cx} {cy})" {common}>'
            f'<rect x="-21" y="-13" width="29" height="25" rx="6" fill="{color}" fill-opacity="0.12"/>'
            f'<path d="M8 -3 L22 -12 V12 L8 3 Z" fill="{color}" fill-opacity="0.34"/>'
            f'<circle cx="-7" cy="-0.5" r="6.3" fill="{color}" fill-opacity="0.17"/>'
            '<path d="M-15 12 V18 H-2"/>'
            '</g>'
        )
    if kind == "reboot":
        return (
            f'<g transform="translate({cx} {cy})" {common}>'
            f'<path d="M-19 -4 A19 19 0 0 1 15 -12" fill="none"/>'
            '<path d="M15 -20 V-12 H7" fill="none"/>'
            f'<path d="M19 4 A19 19 0 0 1 -15 12" fill="none"/>'
            '<path d="M-15 20 V12 H-7" fill="none"/>'
            f'<circle cx="0" cy="0" r="4.2" fill="{color}" stroke="none"/>'
            '</g>'
        )
    if kind == "desktop":
        return (
            f'<g transform="translate({cx} {cy})" {common}>'
            f'<rect x="-21" y="-17" width="42" height="28" rx="5.5" fill="{color}" fill-opacity="0.10"/>'
            '<path d="M-5 11 V18 M-14 19 H14"/>'
            '<path d="M-12 -3 V1 M-5 -8 V1 M2 -5 V1 M9 -11 V1" stroke-width="3.2"/>'
            '</g>'
        )
    # cart
    return (
        f'<g transform="translate({cx} {cy})" {common}>'
        '<path d="M-22 -14 H-15 L-9 8 H13 L19 -7 H-12"/>'
        f'<path d="M-9 8 L-11 13 H15" stroke-opacity="0.8"/>'
        f'<circle cx="-7" cy="19" r="3.1" fill="{color}" stroke="none"/>'
        f'<circle cx="11" cy="19" r="3.1" fill="{color}" stroke="none"/>'
        '<path d="M-4 -1 H10" stroke-opacity="0.65"/>'
        '</g>'
    )


def project_svg(t: dict, theme: str, project: dict, index: int) -> str:
    accent = ICON_ACCENTS[theme][project["accent"]]
    body = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="176" viewBox="0 0 1200 176" role="img" aria-labelledby="title desc">
<title id="title">{esc(project["title"])}</title>
<desc id="desc">{esc(project["desc"])} {esc(project["label"])}. {project["url"]}</desc>
{art_defs(t, theme)}
<defs><clipPath id="frame"><rect width="1200" height="176" rx="32"/></clipPath></defs>
<g clip-path="url(#frame)">
  <rect width="1200" height="176" fill="{t["bg"]}"/>
  <rect x="760" width="440" height="176" fill="url(#dots)" opacity="{t["grid_opacity"]}"/>
  <circle cx="1180" cy="10" r="250" fill="url(#glowA)"/>
  <g filter="url(#raisedSm)">
    <rect x="24" y="17" width="1152" height="132" rx="26" fill="url(#cardgrad)" stroke="{t["card_border"]}" stroke-width="1.15"/>
  </g>
  <rect x="46" y="40" width="86" height="86" rx="23" fill="url(#tilegrad)" stroke="{t["tile_border"]}" stroke-width="1.1"/>
'''
    body = body.replace('<?xml version="1.0" encoding="UTF-8"?>\n', "")
    return body + f'''  {project_glyph(project["icon"], 89, 83, accent, t["tile"])}
  <circle cx="116" cy="57" r="2.2" fill="{accent}" opacity="0.8"/>
  <text x="154" y="52" font-family="{MONO}" font-size="10.7" font-weight="700" letter-spacing="1.35" fill="{accent}">{esc(project["label"])}</text>
  <text x="153" y="86" font-family="{SANS}" font-size="26" font-weight="800" letter-spacing="-0.5" fill="{t["ink"]}">{esc(project["title"])}</text>
  <text x="154" y="119" font-family="{SANS}" font-size="15.4" fill="{t["muted"]}">{esc(project["desc"])}</text>
  <text x="1144" y="62" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.15" fill="{t["subtle"]}">{index:02d} / 04</text>
  <text x="1144" y="102" text-anchor="end" font-family="{SANS}" font-size="13.8" font-weight="700" fill="{accent}">открыть  ↗</text>
  <rect x="0" y="0" width="1200" height="176" rx="32" fill="none" stroke="{t["line"]}" stroke-width="1.2"/>
</g>
</svg>
'''


CATEGORY_MAP = {
    "Python": "Python",
    "C#": "C#",
    "Go": "Go",
    "HTML": "Web",
    "CSS": "Web",
    "JavaScript": "Web",
    "TypeScript": "Web",
    "SCSS": "Web",
    "Vue": "Web",
    "Batchfile": "Scripts",
    "PowerShell": "Scripts",
    "Shell": "Scripts",
    "Dockerfile": "Scripts",
}


def categories_from(languages: dict) -> list[tuple[str, int]]:
    totals: dict[str, int] = {}
    for language, size in languages.items():
        cat = CATEGORY_MAP.get(language, "Other")
        totals[cat] = totals.get(cat, 0) + int(size)
    order = ["Python", "C#", "Web", "Scripts", "Go", "Other"]
    return [(name, totals[name]) for name in order if totals.get(name, 0) > 0]


def stats_svg(t: dict, theme: str, stats: dict) -> str:
    total = sum(stats["languages"].values()) or 1
    cats = categories_from(stats["languages"])
    colors = LANG_META[theme]
    tiles = [
        ("ПРОЕКТОВ", str(stats["repos"])),
        ("ЗВЁЗД", str(stats["stars"])),
        ("ПОДПИСЧИКОВ", str(stats["followers"])),
        ("GITHUB С", str(stats["since"])),
    ]
    margin = 38
    gap = 18
    tile_w = (1200 - margin * 2 - gap * 3) / 4
    tile_svg = ""
    for i, (label, value) in enumerate(tiles):
        x = margin + i * (tile_w + gap)
        tile_svg += f'''
  <g filter="url(#raisedSm)">
    <rect x="{x:.2f}" y="66" width="{tile_w:.2f}" height="87" rx="21" fill="url(#tilegrad)" stroke="{t["tile_border"]}" stroke-width="1.1"/>
  </g>
  <circle cx="{x + 21:.2f}" cy="95" r="3" fill="{t["accent"]}"/>
  <text x="{x + 33:.2f}" y="99" font-family="{MONO}" font-size="10.3" font-weight="600" letter-spacing="1.15" fill="{t["muted"]}">{esc(label)}</text>
  <text x="{x + 19:.2f}" y="137" font-family="{MONO}" font-size="35" font-weight="700" letter-spacing="-1" fill="{t["ink"]}">{esc(value)}</text>
'''
    bar_x, bar_y, bar_w, bar_h = margin, 203, 1124, 16
    segments = ""
    cursor = float(bar_x)
    legend = ""
    for i, (name, size) in enumerate(cats):
        width = bar_w * size / total
        visible = max(width - 4, 1.5) if i < len(cats) - 1 else width
        color = colors.get(name, colors["Other"])
        segments += (
            f'<rect x="{cursor:.2f}" y="{bar_y}" width="{visible:.2f}" height="{bar_h}" '
            f'rx="5.5" fill="{color}"/>'
        )
        cursor += width
        lx = margin + 2 + i * (bar_w / max(len(cats), 1))
        pct = round(100 * size / total)
        legend += (
            f'<circle cx="{lx + 4:.2f}" cy="251" r="4.3" fill="{color}"/>'
            f'<text x="{lx + 15:.2f}" y="255.5" font-family="{SANS}" font-size="13.3" font-weight="600" fill="{t["muted"]}">'
            f'{esc(name)} {pct}%</text>'
        )
    try:
        display_date = date.fromisoformat(str(stats.get("date", ""))).strftime("%d.%m.%Y")
    except ValueError:
        display_date = str(stats.get("date", ""))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="310" viewBox="0 0 1200 310" role="img" aria-labelledby="title desc">
<title id="title">GitHub в цифрах — {esc(stats["repos"])} проектов, {esc(stats["stars"])} звёзд, {esc(stats["followers"])} подписчиков</title>
<desc id="desc">Публичные проекты LogicStackDev на GitHub, звёзды, подписчики и распределение языков программирования по байтам кода. Обновлено {esc(display_date)}.</desc>
{art_defs(t, theme)}
<defs>
  <clipPath id="frame"><rect width="1200" height="310" rx="32"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  <rect width="1200" height="310" fill="{t["bg"]}"/>
  <rect x="640" width="560" height="310" fill="url(#dots)" opacity="{t["grid_opacity"]}"/>
  <circle cx="1170" cy="0" r="310" fill="url(#glowA)"/>
  <circle cx="40" cy="320" r="270" fill="url(#glowB)"/>
</g>
  <text x="{margin}" y="48" font-family="{MONO}" font-size="12.2" font-weight="700" letter-spacing="2.35" fill="{t["accent"]}">GITHUB // DASHBOARD</text>
  <text x="1162" y="48" text-anchor="end" font-family="{SANS}" font-size="11.3" fill="{t["subtle"]}">обновлено {esc(display_date)}</text>
{tile_svg}
  <text x="{margin + 2}" y="191" font-family="{MONO}" font-size="10.4" font-weight="600" letter-spacing="1.55" fill="{t["muted"]}">ЯЗЫКИ ПРОЕКТОВ</text>
  {segments}
  {legend}
  <text x="{margin + 1}" y="291" font-family="{SANS}" font-size="10.8" fill="{t["subtle"]}">по байтам кода в публичных проектах · обновляется через GitHub Actions</text>
  <rect x="0.7" y="0.7" width="1198.6" height="308.6" rx="31.3" fill="none" stroke="{t["line"]}" stroke-width="1.2"/>
</svg>
'''


def build(stats: dict, only: str | None = None) -> list[Path]:
    ASSETS.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    if only != "stats":
        for theme_name, t in THEMES.items():
            p = ASSETS / f"hero-{theme_name}.svg"
            p.write_text(hero_svg(t, theme_name), encoding="utf-8")
            written.append(p)
            p = ASSETS / f"services-{theme_name}.svg"
            p.write_text(services_svg(t, theme_name), encoding="utf-8")
            written.append(p)
            p = ASSETS / f"stack-{theme_name}.svg"
            p.write_text(stack_svg(t, theme_name), encoding="utf-8")
            written.append(p)
            (ASSETS / "works").mkdir(exist_ok=True)
            for work in WORKS:
                p = ASSETS / "works" / f"{work['slug']}-{theme_name}.svg"
                p.write_text(work_svg(t, theme_name, work), encoding="utf-8")
                written.append(p)
            (ASSETS / "projects").mkdir(exist_ok=True)
            for i, project in enumerate(PROJECTS):
                p = ASSETS / "projects" / f"{project['slug']}-{theme_name}.svg"
                p.write_text(project_svg(t, theme_name, project, i + 1), encoding="utf-8")
                written.append(p)
    for theme_name, t in THEMES.items():
        p = ASSETS / f"stats-{theme_name}.svg"
        p.write_text(stats_svg(t, theme_name, stats), encoding="utf-8")
        written.append(p)
    return written


def github_get(url: str, token: str | None) -> object:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "logicstacks-profile-builder",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)


def fetch_stats(user: str, token: str | None) -> dict:
    profile = github_get(f"https://api.github.com/users/{user}", token)
    repos = github_get(f"https://api.github.com/users/{user}/repos?per_page=100&type=owner&sort=updated", token)
    excluded = {user.lower(), "mikhail-sergeev-dev", "ai-assistant"}
    projects = [
        r for r in repos
        if not r.get("fork") and not r.get("archived")
        and str(r.get("name", "")).lower() not in excluded
        and int(r.get("size", 0)) > 0
    ]
    languages: dict[str, int] = {}
    for repo in projects:
        data = github_get(repo["languages_url"], token)
        if isinstance(data, dict):
            for language, size in data.items():
                languages[language] = languages.get(language, 0) + int(size)
    return {
        "repos": len(projects),
        "stars": sum(int(r.get("stargazers_count", 0)) for r in projects),
        "followers": profile["followers"],
        "since": int(str(profile["created_at"])[:4]),
        "date": date.today().isoformat(),
        "languages": dict(sorted(languages.items(), key=lambda kv: kv[1], reverse=True)),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true", help="refresh stats from the GitHub API")
    parser.add_argument("--only", choices=["stats"], help="regenerate only the stats dashboard")
    parser.add_argument("--user", default=os.environ.get("GITHUB_USER", DEFAULT_USER))
    args = parser.parse_args()
    if args.fetch:
        stats = fetch_stats(args.user, os.environ.get("GITHUB_TOKEN"))
        STATS_FILE.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"refreshed stats for {args.user}: {stats['repos']} projects, {stats['stars']} stars")
    else:
        stats = json.loads(STATS_FILE.read_text(encoding="utf-8"))
    for path in build(stats, only=args.only):
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
