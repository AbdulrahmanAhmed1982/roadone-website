#!/usr/bin/env python3
"""Road One static site generator.

    python3 tools/build.py            # build all pages into the repository root

Sources: src/legacy (original page bodies, kept), tools/content_*.py (new content),
tools/i18n.py (interface strings), src/css, src/js. Output: ar/ en/ fr/ ... index.html,
assets/css/site.css, assets/js/site.js, assets/data/*.json, sitemap.xml, robots.txt,
llms.txt, 404.html. GitHub Pages serves the repository root as before.
"""
import datetime as dt
import hashlib
import html
import json
import re
import os
import shutil
import sys
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent))
from i18n import LANGS, ORDER, UI  # noqa: E402
from content_services import GROUPS, SERVICES, SVC  # noqa: E402
from content_taxes import TAXES, TAX, KEY_DATES, NEWS, SRC, SRC_NAMES, REVIEWED, REVIEWED_TXT, src as src_of  # noqa: E402
from content_pages import PAGES, FEATURES  # noqa: E402
from content_intl import INTL, SLUGS  # noqa: E402
from content_library import GROUPS as LIB_GROUPS, KINDS as LIB_KINDS, UI as LIB_UI, PATH as LIB_PATH, link as lib_link, fta_all  # noqa: E402
from content_packages import PACKAGES, PKG_UI, PER, price_txt, all_plans, plan_highlights  # noqa: E402
import content_library, content_packages, content_pages, content_services, content_taxes  # noqa: E402,F401
import translate_html as TR  # noqa: E402

# ----------------------------------------------------------------------------- config
SITE_URL = 'https://abdulrahmanahmed1982.github.io/roadone-website'  # change when roadone.ae goes live
LEGACY_URL = 'https://roadone.ae'
WHATSAPP = '971504059633'
PHONE = '+971 50 405 9633'
PHONE_HREF = '+971504059633'
EMAIL = 'info@roadone.ae'
INSTAGRAM = 'https://www.instagram.com/roadone.tax/'
INSTAGRAM_HANDLE = '@roadone.tax'
LINKEDIN = ''  # company LinkedIn URL: leave empty until the page exists (icon shows as "coming soon")
# Lead forms: set FORM_ENDPOINT to a CRM / webhook URL (HubSpot, Zoho, Odoo, Make, Zapier, Formspree...).
# Empty = enquiries are handed off to WhatsApp. FORM_FORMAT: 'json' or 'form' (application/x-www-form-urlencoded).
FORM_ENDPOINT = ''
FORM_FORMAT = 'json'
TODAY = dt.date.fromisoformat(REVIEWED)
ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / 'src'
LEG = SRC_DIR / 'legacy'
MARK_D = (SRC_DIR / 'partials' / 'mark_d.txt').read_text().strip()
FULL = ['ar', 'en']
INTL_LANGS = [l for l in ORDER if l not in FULL]
# While a translated language is being built, OUT holds its code: every page is rendered from the English content
# and layout() translates it (see translate_html.py). Owner rule, Dec 2026: every page exists in every language.
OUT = None

E = html.escape


def img_url(pid, w, h=None):
    u = f'https://images.unsplash.com/photo-{pid}?auto=format&fit=crop&w={w}&q=70'
    return u + (f'&h={h}' if h else '')


def photo_or_icon(pid, ic, cls='', **kw):
    """A photo, or (owner, 20 Dec 2026: no off-topic photos such as calculators) a plain navy panel with the topic icon."""
    if pid:
        return picture(pid, '', cls, **kw)
    return f'<div class="{cls} img-ph" aria-hidden="true">{icon(ic or "file")}</div>'


def picture(pid, alt, cls='', sizes='100vw', eager=False, widths=(480, 768, 1200, 1800), ratio=None):
    srcset = ', '.join(f'{img_url(pid, w, int(w * ratio) if ratio else None)} {w}w' for w in widths)
    mid = widths[len(widths) // 2]
    attrs = 'fetchpriority="high" loading="eager"' if eager else 'loading="lazy"'
    return (f'<img class="{cls}" src="{img_url(pid, mid, int(mid * ratio) if ratio else None)}" srcset="{srcset}" sizes="{sizes}" '
            f'alt="{E(alt)}" {attrs} decoding="async">')


# ----------------------------------------------------------------------------- icons
ICONS = {
    'search': '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>', 'close': '<path d="M6 6l12 12M18 6 6 18"/>',
    'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>', 'chev': '<path d="m6 9 6 6 6-6"/>',
    'check': '<path d="M20 6 9 17l-5-5"/>', 'pause': '<path d="M9 5v14M15 5v14"/>', 'play': '<path d="M7 5v14l12-7z"/>',
    'palette': '<path d="M12 3a9 9 0 1 0 0 18c1.1 0 1.6-.8 1.6-1.6 0-.9-.6-1.3-.6-2.1 0-.8.7-1.5 1.6-1.5H17a4 4 0 0 0 4-4c0-4.9-4-8.8-9-8.8z"/><circle cx="7.5" cy="11" r="1"/><circle cx="10" cy="7" r="1"/><circle cx="14.5" cy="7" r="1"/>',
    'a11y': '<circle cx="12" cy="4.5" r="1.6"/><path d="M5 8.5c2.2.6 4.5 1 7 1s4.8-.4 7-1M12 9.5V14m0 0-3 6.5M12 14l3 6.5"/>',
    'scale': '<path d="M12 4v16M7 20h10M5 8h14M5 8l-3 6a3 3 0 0 0 6 0zM19 8l-3 6a3 3 0 0 0 6 0z"/>',
    'ledger': '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h8M8 11h8M8 15h5"/>',
    'chip': '<rect x="7" y="7" width="10" height="10" rx="1.5"/><path d="M9 3v4M15 3v4M9 17v4M15 17v4M3 9h4M3 15h4M17 9h4M17 15h4"/>',
    'id': '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2.2"/><path d="M6 16c.6-1.6 1.7-2.4 3-2.4s2.4.8 3 2.4M14.5 10H18M14.5 13.5H18"/>',
    'receipt': '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
    'building': '<path d="M4 21V5a2 2 0 0 1 2-2h7a2 2 0 0 1 2 2v16M15 9h3a2 2 0 0 1 2 2v10M3 21h18M8 7h3M8 11h3M8 15h3"/>',
    'file': '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
    'bottle': '<path d="M10 3h4v4l1.5 2.5V20a1 1 0 0 1-1 1h-5a1 1 0 0 1-1-1V9.5L10 7z"/><path d="M8.5 13h7"/>',
    'layers': '<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5"/>',
    'refresh': '<path d="M20 11a8 8 0 0 0-14.3-4.9L4 8M4 4v4h4M4 13a8 8 0 0 0 14.3 4.9L20 16M20 20v-4h-4"/>',
    'bell': '<path d="M6 16V11a6 6 0 1 1 12 0v5l1.5 2h-15z"/><path d="M10 20a2 2 0 0 0 4 0"/>',
    'chart': '<path d="M4 20V4M4 20h16"/><path d="M8 16v-4M12 16V8M16 16v-6"/>',
    'shield': '<path d="M12 3 5 6v6c0 4.2 3 7.7 7 9 4-1.3 7-4.8 7-9V6z"/><path d="m9 12 2 2 4-4"/>',
    'gavel': '<path d="m14 4 6 6M11 7l6 6M12.5 5.5l-6 6 6 6 6-6M7 15l-4 4"/>',
    'invoice': '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M12 15v2"/>',
    'calendar': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'pin': '<path d="M12 21s-7-6.2-7-12a7 7 0 0 1 14 0c0 5.8-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    'insta': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".8" fill="currentColor"/>',
    'wa': '<path d="M4 20l1.2-3.9A8.5 8.5 0 1 1 8 19z"/><path d="M9 8.5c.2 2.9 3.6 6.3 6.5 6.5l1-1.6-2-1-1 .8a5 5 0 0 1-2.7-2.7l.8-1-1-2z" fill="currentColor" stroke="none"/>',
    'download': '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>', 'ext': '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    'news': '<rect x="3" y="5" width="15" height="15" rx="2"/><path d="M18 9h3v9a2 2 0 0 1-2 2M7 9h7M7 13h7M7 17h4"/>',
    'spark': '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/>',
    'flag': '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
    'linkedin': '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/>',
    'x': '<path d="M6 6l12 12M18 6 6 18"/>',
    'tag': '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="7.5" r="1.2" fill="currentColor"/>',
}


def icon(name, cls='icon'):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICONS.get(name, ICONS["spark"])}</svg>'


def mark(color=True):
    if color:
        return ('<svg class="mark mark--color" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2256 2504" fill="url(#ro-mark-g)" aria-hidden="true">'
                '<defs><linearGradient id="ro-mark-g" x1="0.3" y1="0" x2="0.62" y2="1"><stop offset="0" stop-color="#001C54"/>'
                '<stop offset=".5" stop-color="#0A4FA6"/><stop offset="1" stop-color="#00B2F3"/></linearGradient></defs>'
                f'<path transform="translate(0,2504) scale(0.1,-0.1)" d="{MARK_D}"/></svg>')
    return (f'<svg class="mark" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2256 2504" fill="currentColor" aria-hidden="true">'
            f'<path transform="translate(0,2504) scale(0.1,-0.1)" d="{MARK_D}"/></svg>')


# ----------------------------------------------------------------------------- helpers
MONTHS = {
    'ar': ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'],
    'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
    'fr': ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'],
    'es': ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'],
    'de': ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'],
    'ru': ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря'],
    'hi': ['जनवरी', 'फ़रवरी', 'मार्च', 'अप्रैल', 'मई', 'जून', 'जुलाई', 'अगस्त', 'सितंबर', 'अक्टूबर', 'नवंबर', 'दिसंबर'],
    'ur': ['جنوری', 'فروری', 'مارچ', 'اپریل', 'مئی', 'جون', 'جولائی', 'اگست', 'ستمبر', 'اکتوبر', 'نومبر', 'دسمبر'],
}


def fmt_date(iso, lang):
    d = dt.date.fromisoformat(iso)
    if lang == 'zh':
        return f'{d.year}年{d.month}月{d.day}日'
    if lang == 'de':
        return f'{d.day}. {MONTHS["de"][d.month - 1]} {d.year}'
    return f'{d.day} {MONTHS[lang][d.month - 1]} {d.year}'


def T(lang):
    return UI[lang]


def P(lang):
    return PAGES[lang]


def dirarrow(lang):
    return icon('arrow', 'icon icon-dir')


def depth_prefix(lang, path):
    segs = [s for s in f'{lang}/{path}'.split('/') if s]
    return '../' * len(segs)


def abs_url(lang, path):
    return f'{SITE_URL}/{lang}/{path}'


def tr_legacy_urls(s):
    s = s.replace(LEGACY_URL + '/', SITE_URL + '/').replace(LEGACY_URL, SITE_URL)
    return s.replace('roodone.tax', 'roadone.tax')


# ----------------------------------------------------------------------------- page registry
PAGES_OUT = []        # list of dict(lang, path, html)
SEARCH = {l: [] for l in ORDER}
ALT = {}              # key -> {lang: path}


def register_alt(key, lang, path):
    ALT.setdefault(key, {})[lang] = path


# Pages that exist in every language
ALL_LANG_KEYS = {'home': '', 'services': 'services/', 'library': 'legislation/', 'profile': 'company-profile/', 'contact': 'contact/'}
for _k, _p in ALL_LANG_KEYS.items():
    for _l in ORDER:
        register_alt(_k, _l, _p)


def legacy_paths(lang):
    out = []
    for f in sorted((LEG / lang).rglob('main.html')):
        rel = f.parent.relative_to(LEG / lang).as_posix()
        out.append('' if rel == '_home' else rel + '/')
    return out


for _l in ORDER:
    for _p in legacy_paths('en'):
        if _p in ('', 'services/', 'contact/'):
            continue
        register_alt('p:' + _p, _l, _p)
    for s in SERVICES:
        register_alt('p:services/' + s['slug'] + '/', _l, 'services/' + s['slug'] + '/')
    for t in TAXES:
        register_alt('p:taxes/' + t['slug'] + '/', _l, 'taxes/' + t['slug'] + '/')
    for _p in ('taxes/', 'key-dates/', 'updates/', 'updates/e-invoicing/', 'search/', 'packages/'):
        register_alt('p:' + _p, _l, _p)


def key_for(lang, path):
    for k, m in ALT.items():
        if m.get(lang) == path:
            return k
    return None


# ----------------------------------------------------------------------------- layout pieces
def nav_items(lang, R):
    t = T(lang)
    L = R + lang + '/'
    full = lang in FULL
    if full:
        svc_cols = []
        for g in GROUPS:
            items = ''.join(f'<li><a href="{L}services/{s["slug"]}/">{E(s[lang]["title"])}</a></li>' for s in SERVICES if s['group'] == g['key'])
            svc_cols.append(f'<div class="mega-col"><p class="mega-h">{icon(g["icon"])}<span>{E(g[lang]["title"])}</span></p><ul>{items}</ul></div>')
        pu = PKG_UI[lang]
        pk_items = ''.join(f'<li><a href="{L}packages/#{pk["id"]}">{E(pk[lang]["title"])}</a></li>' for pk in PACKAGES)
        svc_cols.append(f'<div class="mega-col"><p class="mega-h">{icon("tag")}<span>{E(pu["group"])}</span></p><ul>{pk_items}<li><a href="{L}packages/"><strong>{E(pu["all"])}</strong></a></li></ul></div>')
        svc_menu = (f'<div class="mega" id="m-services"><div class="mega-grid">{"".join(svc_cols)}</div>'
                    f'<a class="mega-all" href="{L}services/">{E(t["all_services"])} {dirarrow(lang)}</a></div>')
        tax_items = ''.join(f'<li><a href="{L}taxes/{x["slug"]}/"><strong>{E(x[lang]["name"])}</strong><span>{E(x[lang]["start_txt"])}</span></a></li>' for x in TAXES)
        tax_menu = (f'<div class="mega mega--sm" id="m-taxes"><ul class="mega-list">'
                    f'<li><a href="{L}taxes/"><strong>{E(t["all_taxes"])}</strong></a></li>{tax_items}'
                    f'<li><a href="{L}key-dates/"><strong>{E(t["nav_keydates"])}</strong></a></li></ul></div>')
        upd_menu = (f'<div class="mega mega--sm" id="m-updates"><ul class="mega-list">'
                    f'<li><a href="{L}updates/"><strong>{E(t["nav_news"])}</strong></a></li>'
                    f'<li><a href="{L}updates/e-invoicing/"><strong>{E(FEATURES[0][lang]["tag"])}</strong></a></li>'
                    f'<li><a href="{L}insights/"><strong>{E(t["nav_insights"])}</strong></a></li>'
                    f'<li><a href="{L}faq/"><strong>{E(t["nav_faq"])}</strong></a></li></ul></div>')

        def dd(key, label, menu, href):
            return (f'<li class="has-dd{" has-dd--wide" if key == "services" else ""}" data-nav-key="{key}"><a class="dd-link" href="{href}">{E(label)}</a>'
                    f'<button class="dd-btn" type="button" aria-expanded="false" aria-controls="m-{key}"><span class="sr-only">{E(label)}</span>{icon("chev")}</button>{menu}</li>')
        items = [
            f'<li data-nav-key="home"><a href="{L}">{E(t["nav_home"])}</a></li>',
            f'<li data-nav-key="about"><a href="{L}about/">{E(t["nav_about"])}</a></li>',
            dd('services', t['nav_services'], svc_menu, f'{L}services/'),
            dd('taxes', t['nav_taxes'], tax_menu, f'{L}taxes/'),
            f'<li data-nav-key="library"><a href="{L}{LIB_PATH}">{E(LIB_UI[lang]["nav"])}</a></li>',
            dd('updates', t['nav_updates'], upd_menu, f'{L}updates/'),
            f'<li data-nav-key="profile"><a href="{L}company-profile/">{E(t["nav_profile"])}</a></li>',
            f'<li data-nav-key="contact"><a href="{L}contact/">{E(t["nav_contact"])}</a></li>',
        ]
    else:
        items = [
            f'<li data-nav-key="home"><a href="{L}">{E(t["nav_home"])}</a></li>',
            f'<li data-nav-key="services"><a href="{L}services/">{E(t["nav_services"])}</a></li>',
            f'<li data-nav-key="library"><a href="{L}{LIB_PATH}">{E(LIB_UI[lang]["nav"])}</a></li>',
            f'<li data-nav-key="profile"><a href="{L}company-profile/">{E(t["nav_profile"])}</a></li>',
            f'<li data-nav-key="contact"><a href="{L}contact/">{E(t["nav_contact"])}</a></li>',
        ]
    return ''.join(items)


def lang_menu(lang, path, R):
    k = key_for(lang, path)
    t = T(lang)
    rows = []
    for l in ORDER:
        info = LANGS[l]
        target = ALT.get(k, {}).get(l) if k else None
        fb = target is None
        href = R + l + '/' + (target or '')
        cur = ' aria-current="true"' if l == lang else ''
        note = f'<span class="lang-fb">{E(t["home"])}</span>' if fb and l != lang else ''
        rows.append(f'<li><a href="{href}" hreflang="{info["html"]}" lang="{info["html"]}" dir="{info["dir"]}" data-lang-switch="{l}"{cur}'
                    f'{" title=" + chr(34) + E(t["lang_unavailable"]) + chr(34) if fb and l != lang else ""}>'
                    f'<span class="lang-name">{E(info["name"])}</span>{note}</a></li>')
    return ''.join(rows)


THEMES = [('classic', '#102C54', '#C5A466'), ('royal', '#0A4FA6', '#00B2F3'), ('sand', '#7D5F28', '#E9E2D3'), ('midnight', '#0C2344', '#DCC79A')]


def linkedin_link(lang, cls='icon', label=False):
    t = T(lang)
    if LINKEDIN:
        return f'<a class="li-link" href="{LINKEDIN}" rel="noopener" target="_blank" aria-label="LinkedIn">{icon("linkedin", cls)}{"<span>LinkedIn</span>" if label else ""}</a>'
    return (f'<span class="li-link li-soon" title="LinkedIn · {E(t["soon"])}">{icon("linkedin", cls)}'
            f'<span class="{"" if label else "sr-only"}">LinkedIn ({E(t["soon"])})</span></span>')


def header(lang, path, R, nav_key):
    t = T(lang)
    info = LANGS[lang]
    L = R + lang + '/'
    themes = ''.join(f'<button type="button" class="swatch" data-theme-set="{k}" aria-pressed="false" style="--a:{a};--b:{b}">'
                     f'<span class="sr-only">{E(t["theme_" + k])}</span><span class="swatch-dot" aria-hidden="true"></span><span class="swatch-label" aria-hidden="true">{E(t["theme_" + k])}</span></button>'
                     for k, a, b in THEMES)
    a11y = f'''
      <div class="a11y-row"><span id="a11y-size-l">{E(t["a11y_text"])}</span><div class="a11y-size" role="group" aria-labelledby="a11y-size-l">
        <button type="button" data-a11y-font="-1" aria-label="{E(t["a11y_smaller"])}">A−</button><output data-a11y-font-out>100%</output><button type="button" data-a11y-font="1" aria-label="{E(t["a11y_bigger"])}">A+</button></div></div>
      <div class="a11y-toggles">
        <button type="button" data-a11y="contrast" aria-pressed="false">{E(t["a11y_contrast"])}</button>
        <button type="button" data-a11y="lowvision" aria-pressed="false">{E(t["a11y_lowvision"])}</button>
        <button type="button" data-a11y="motion" aria-pressed="false">{E(t["a11y_motion"])}</button>
        <button type="button" data-a11y="links" aria-pressed="false">{E(t["a11y_links"])}</button>
        <button type="button" data-a11y="spacing" aria-pressed="false">{E(t["a11y_spacing"])}</button>
      </div>
      <button type="button" class="panel-reset" data-a11y-reset>{icon("refresh")}<span>{E(t["a11y_reset"])}</span></button>
      <p class="panel-note">{E(t["a11y_note"])}</p>'''
    return f'''<a class="skip-link" href="#main">{E(t["skip"])}</a>
<header class="site-header" data-header>
  <div class="topbar"><div class="container topbar-inner"><p class="topbar-tag">{E(t["tagline"])}</p>
    <ul class="topbar-links"><li><a href="https://wa.me/{WHATSAPP}" rel="noopener" target="_blank">{icon("wa", "icon icon-sm")}<span dir="ltr">{PHONE}</span></a></li>
    <li><a href="{INSTAGRAM}" rel="noopener" target="_blank">{icon("insta", "icon icon-sm")}<bdi dir="ltr">{INSTAGRAM_HANDLE}</bdi></a></li>
    <li>{linkedin_link(lang, "icon icon-sm")}</li></ul></div></div>
  <div class="container header-inner">
    <a class="brand" href="{L}" aria-label="{E(t["brand"])} — {E(t["home"])}">{mark()}<span class="brand-text"><span class="brand-name">{E(t["brand"])}</span><span class="brand-alt" lang="{"en" if lang == "ar" else "ar"}">{E(t["brand_alt"])}</span></span></a>
    <nav class="site-nav" id="site-nav" aria-label="{E(t["menu"])}" data-nav data-current="{nav_key}">
      <ul class="nav-list">{nav_items(lang, R)}</ul>
      <a class="btn btn-gold nav-cta-m" href="{L}{"book-consultation/" if lang in FULL else "contact/"}">{E(t["cta_book"])}</a>
    </nav>
    <div class="tools">
      <button class="tool" type="button" data-search-open aria-haspopup="dialog" aria-label="{E(t["search"])}">{icon("search")}</button>
      <div class="pop"><button class="tool" type="button" aria-expanded="false" aria-controls="p-a11y" data-pop aria-label="{E(t["a11y_label"])}">{icon("a11y")}</button>
        <div class="pop-panel" id="p-a11y" role="group" aria-label="{E(t["a11y_label"])}" hidden><p class="panel-h">{E(t["a11y_label"])}</p>{a11y}</div></div>
      <div class="pop"><button class="tool" type="button" aria-expanded="false" aria-controls="p-theme" data-pop aria-label="{E(t["theme_label"])}">{icon("palette")}</button>
        <div class="pop-panel pop-panel--theme" id="p-theme" role="group" aria-label="{E(t["theme_label"])}" hidden><p class="panel-h">{E(t["theme_label"])}</p><div class="swatches">{themes}</div>
        <button type="button" class="panel-reset" data-theme-reset>{icon("refresh")}<span>{E(t["theme_reset"])}</span></button></div></div>
      <div class="pop"><button class="tool tool--lang" type="button" aria-expanded="false" aria-controls="p-lang" data-pop aria-label="{E(T(OUT or lang)["lang_label"])}: {E(LANGS[OUT or lang]["name"])}" data-no-tr>{icon("globe")}<span class="tool-lang-code" aria-hidden="true">{(OUT or lang).upper()}</span></button>
        <div class="pop-panel pop-panel--lang" id="p-lang" hidden><p class="panel-h">{E(t["lang_label"])}</p><ul class="lang-list"><!--keep-->{lang_menu(OUT or lang, path, R)}<!--/keep--></ul></div></div>
      <a class="btn btn-gold header-cta" href="{L}{"book-consultation/" if lang in FULL else "contact/"}">{E(t["cta_book"])}</a>
      <button class="tool menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav" data-menu-toggle><span class="menu-open">{icon("menu")}<span class="sr-only">{E(t["menu"])}</span></span><span class="menu-close">{icon("close")}<span class="sr-only">{E(t["close"])}</span></span></button>
    </div>
  </div>
{ticker(lang, R)}
</header>'''


def news_items(lang):
    items = sorted(NEWS, key=lambda n: n['date'], reverse=True)
    out = []
    for n in items:
        ul = 'ar' if lang in ('ar', 'ur') else 'en'
        out.append(dict(date=n['date'], src=SRC_NAMES[n['src']].get(lang, SRC_NAMES[n['src']]['en']), url=n['url'].replace('{l}', ul),
                        t=n['t'].get(lang, n['t']['en'])))
    return out


def ticker(lang, R):
    t = T(lang)
    lis = ''.join(f'<li><a href="{E(n["url"])}" rel="noopener" target="_blank"><time datetime="{n["date"]}">{fmt_date(n["date"], lang)}</time>'
                  f'<span class="tk-src">{E(n["src"])}</span><span class="tk-t">{E(n["t"])}</span><span class="sr-only"> ({E(t["ext"])})</span></a></li>'
                  for n in news_items(lang))
    more = f'<a class="ticker-all" href="{R}{lang}/updates/">{E(t["ticker_all"])}</a>' if lang in FULL else ''
    return f'''<div class="ticker" data-ticker role="region" aria-label="{E(t["ticker_label"])}">
  <div class="container ticker-inner"><p class="ticker-label">{icon("news", "icon icon-sm")}<span>{E(t["ticker_label"])}</span></p>
    <div class="ticker-viewport"><ul class="ticker-track" data-ticker-track>{lis}</ul></div>
    <button class="ticker-btn" type="button" data-ticker-toggle aria-pressed="false" data-l-pause="{E(t["ticker_pause"])}" data-l-play="{E(t["ticker_play"])}">{icon("pause", "icon icon-sm i-pause")}{icon("play", "icon icon-sm i-play")}<span class="sr-only">{E(t["ticker_pause"])}</span></button>{more}</div>
</div>'''


def mt_banner(lang, path, R):
    t = T(lang)
    if LANGS[lang]['reviewed']:
        return ''
    k = key_for(lang, path)
    ar = ALT.get(k, {}).get('ar', '')
    en = ALT.get(k, {}).get('en', '')
    return (f'<div class="mt-notice" role="note"><div class="container mt-inner">{icon("globe")}<p>{E(t["mt_notice"])} '
            f'<a href="{R}ar/{ar}" hreflang="ar" lang="ar">العربية</a> · <a href="{R}en/{en}" hreflang="en" lang="en">English</a></p></div></div>')


def footer(lang, R):
    t = T(lang)
    L = R + lang + '/'
    full = lang in FULL
    if full:
        svc = ''.join(f'<li><a href="{L}services/#g-{g["key"]}">{E(g[lang]["title"])}</a></li>' for g in GROUPS)
        svc += ''.join(f'<li><a href="{L}services/{s}/">{E(SVC[s][lang]["title"])}</a></li>' for s in ('accounting-bookkeeping', 'einvoicing', 'accounting-systems'))
        tax = ''.join(f'<li><a href="{L}taxes/{x["slug"]}/">{E(x[lang]["name"])}</a></li>' for x in TAXES) + f'<li><a href="{L}key-dates/">{E(t["nav_keydates"])}</a></li><li><a href="{L}{LIB_PATH}">{E(LIB_UI[lang]["nav"])}</a></li>'
        co = (f'<li><a href="{L}about/">{E(t["nav_about"])}</a></li><li><a href="{L}company-profile/">{E(t["nav_profile"])}</a></li>'
              f'<li><a href="{L}industries/">{E(t["nav_industries"])}</a></li><li><a href="{L}updates/">{E(t["nav_updates"])}</a></li>'
              f'<li><a href="{L}faq/">{E(t["nav_faq"])}</a></li><li><a href="{L}contact/">{E(t["nav_contact"])}</a></li>')
        cols = (f'<div><h2 class="footer-h">{E(t["footer_services"])}</h2><ul class="footer-links">{svc}</ul></div>'
                f'<div><h2 class="footer-h">{E(t["footer_taxes"])}</h2><ul class="footer-links">{tax}</ul></div>'
                f'<div><h2 class="footer-h">{E(t["footer_company"])}</h2><ul class="footer-links">{co}</ul></div>')
        legal = f'<ul><li><a href="{L}privacy/">{E(t["footer_privacy"])}</a></li><li><a href="{L}terms/">{E(t["footer_terms"])}</a></li></ul>'
    else:
        I = INTL[lang]
        svc = ''.join(f'<li><a href="{L}services/#g-{g["key"]}">{E(I["groups"][i][0])}</a></li>' for i, g in enumerate(GROUPS))
        co = (f'<li><a href="{L}{LIB_PATH}">{E(LIB_UI[lang]["nav"])}</a></li><li><a href="{L}company-profile/">{E(t["nav_profile"])}</a></li><li><a href="{L}contact/">{E(t["nav_contact"])}</a></li>'
              f'<li><a href="{R}en/" hreflang="en" lang="en">English</a></li><li><a href="{R}ar/" hreflang="ar" lang="ar">العربية</a></li>')
        cols = (f'<div><h2 class="footer-h">{E(t["footer_services"])}</h2><ul class="footer-links">{svc}</ul></div>'
                f'<div><h2 class="footer-h">{E(t["footer_company"])}</h2><ul class="footer-links">{co}</ul></div>')
        legal = f'<ul><li><a href="{R}en/privacy/" hreflang="en">{E(t["footer_privacy"])}</a></li><li><a href="{R}en/terms/" hreflang="en">{E(t["footer_terms"])}</a></li></ul>'
    year = TODAY.year
    return f'''<footer class="site-footer">
  <div class="container footer-insta"><div>{icon("insta")}<p><strong>{E(t["instagram"])}</strong> <a href="{INSTAGRAM}" rel="noopener" target="_blank"><bdi dir="ltr">{INSTAGRAM_HANDLE}</bdi></a></p></div>
    <div class="footer-social"><a class="btn btn-outline-light" href="{INSTAGRAM}" rel="noopener" target="_blank">{icon("insta")}<span>Instagram</span></a>{linkedin_link(lang, "icon", True)}</div></div>
  <div class="container footer-grid {"footer-grid--4" if full else ""}">
    <div class="footer-brand">
      <a class="brand brand--light" href="{L}">{mark(False)}<span class="brand-text"><span class="brand-name">{E(t["brand"])}</span><span class="brand-alt">{E(t["brand_alt"])}</span></span></a>
      <p>{E(t["footer_blurb"])}</p>
      <ul class="footer-contact">
        <li>{icon("pin")}<span>{E(t["footer_location"])}</span></li>
        <li>{icon("phone")}<a href="tel:{PHONE_HREF}" dir="ltr">{PHONE}</a></li>
        <li>{icon("wa")}<a href="https://wa.me/{WHATSAPP}" rel="noopener" target="_blank">{E(t["whatsapp"])}</a></li>
        <li>{icon("mail")}<a href="mailto:{EMAIL}">{EMAIL}</a></li>
        <li>{icon("insta")}<a href="{INSTAGRAM}" rel="noopener" target="_blank"><bdi dir="ltr">{INSTAGRAM_HANDLE}</bdi></a></li>
        <li>{linkedin_link(lang, "icon", True)}</li>
      </ul>
    </div>
    {cols}
  </div>
  <div class="container footer-base">
    <p class="footer-disclaimer">{E(t["footer_disclaimer"])}</p>
    <div class="footer-meta"><p>{E(t["footer_rights"].replace("{y}", str(year)))}</p>{legal}</div>
  </div>
</footer>
<a class="wa-float" href="https://wa.me/{WHATSAPP}" rel="noopener" target="_blank" aria-label="{E(t["whatsapp"])}">{icon("wa")}</a>
<button class="to-top" type="button" data-to-top aria-label="{E(t["back_top"])}" hidden>{icon("chev")}</button>'''


def search_dialog(lang, R):
    t = T(lang)
    chips = ''.join(f'<li><button type="button" class="chip" data-search-term="{E(x)}">{E(x)}</button></li>' for x in t['trending'])
    return f'''<dialog class="search-dialog" data-search-dialog aria-labelledby="search-title">
  <form class="search-box" role="search" method="get" action="{R}{lang if lang in FULL else "en"}/search/" data-search-form>
    <h2 class="sr-only" id="search-title">{E(t["search_title"])}</h2>
    <label class="sr-only" for="q">{E(t["search_ph"])}</label>
    {icon("search")}<input id="q" name="q" type="search" autocomplete="off" placeholder="{E(t["search_ph"])}" data-search-input aria-describedby="search-status" aria-controls="search-results">
    <button type="button" class="tool" data-search-close aria-label="{E(t["close"])}">{icon("close")}</button>
  </form>
  <div class="search-body">
    <div data-search-trending><p class="search-sub">{E(t["search_trending"])}</p><ul class="chips">{chips}</ul></div>
    <p class="sr-only" id="search-status" role="status" aria-live="polite" data-search-status></p>
    <ul class="search-results" id="search-results" data-search-results></ul>
    <p class="search-empty" data-search-empty hidden>{E(t["search_none"])}</p>
  </div>
</dialog>'''


FORM_KEYS = ('required', 'email', 'phone', 'consent', 'summary', 'notConnected', 'whatsappOpened', 'error', 'sending', 'success', 'waIntro')


def form_strings(lang):
    if lang in FULL:
        return json.loads((SRC_DIR / 'data' / f'form_{lang}.json').read_text())
    f = INTL[lang]['f']
    return dict(required=f['required'], email=f['bad_email'], phone=f['bad_phone'], consent=f['need_consent'], summary=f['summary'],
                notConnected='', whatsappOpened=f['wa_opened'], error=f['error'], sending=f['sending'], success=f['success'], waIntro=f['wa_intro'])


ASSET_V = {}


def tr_ld(x, ol):
    """JSON-LD of an English page, for the translated language ol: text values translated, /en/ URLs moved to /ol/."""
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            if k == 'inLanguage':
                out[k] = LANGS[ol]['html']
            elif isinstance(v, str) and k in ('name', 'description', 'headline', 'text', 'alternativeHeadline', 'abstract', 'serviceType', 'articleSection', 'about'):
                out[k] = TR.text_or_en(v, ol)
            else:
                out[k] = tr_ld(v, ol)
        return out
    if isinstance(x, list):
        return [tr_ld(v, ol) for v in x]
    if isinstance(x, str):
        return x.replace(f'{SITE_URL}/en/', f'{SITE_URL}/{ol}/')
    return x


def localize_doc(doc, ol):
    """Translate the <body> of a page rendered from English content into language ol (see translate_html.py)."""
    a = doc.index('<body'); a = doc.index('>', a) + 1
    b = doc.rindex('</body>')
    body = doc[a:b]
    held = []

    def hold(m):
        held.append(m.group(0))
        return f'<x-keep data-i="{len(held) - 1}"></x-keep>'
    body = re.sub(r'<!--keep-->.*?<!--/keep-->|<script\b.*?</script>', hold, body, flags=re.S)
    body = re.sub(r'((?:href|action|src)=")((?:\.\./)+)en/', lambda m: f'{m.group(1)}{m.group(2)}{ol}/', body)
    body = fix_svg_case(TR.fragment(body, ol))
    body = re.sub(r'<x-keep data-i="(\d+)"></x-keep>', lambda m: held[int(m.group(1))].replace('<!--keep-->', '').replace('<!--/keep-->', ''), body)
    return doc[:a] + body + doc[b:]


def layout(lang, path, title, desc, body, *, nav_key='', og_type='website', ld=(), breadcrumbs=None, alt_key=None, robots=None, og_img=None):
    ol = OUT or lang   # language of the page being written (lang is the content language: 'en' for translated pages)
    if OUT:
        body = dirham_prose('<main>' + body + '</main>', 'en')[len('<main>'):-len('</main>')]
        title, desc = TR.text_or_en(title, ol), TR.text_or_en(desc, ol)
        breadcrumbs = [(TR.text_or_en(n, ol), p) for n, p in breadcrumbs] if breadcrumbs else breadcrumbs
        ld = [tr_ld(x, ol) for x in ld]
    R = depth_prefix(lang, path)
    t = T(lang)
    info = LANGS[ol]
    url = abs_url(ol, path)
    k = alt_key or key_for(lang, path)
    alts = ALT.get(k, {ol: path}) if k else {ol: path}
    hl = ''.join(f'<link rel="alternate" hreflang="{LANGS[l]["html"].split("-")[0] if l != "zh" else "zh-Hans"}" href="{abs_url(l, p)}">' for l, p in alts.items())
    xdef = alts.get('ar', alts.get('en', path))
    hl += f'<link rel="alternate" hreflang="x-default" href="{abs_url("ar" if "ar" in alts else "en", xdef)}">'
    og = og_img or f'{SITE_URL}/assets/img/og-{"ar" if ol in ("ar", "ur") else "en"}.png'
    org_id = f'{SITE_URL}/#organization'
    webpage = {'@context': 'https://schema.org', '@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': desc,
               'inLanguage': info['html'], 'isPartOf': {'@id': f'{SITE_URL}/#website'}, 'about': {'@id': org_id}, 'dateModified': REVIEWED}
    lds = [webpage, ORG_LD, WEBSITE_LD] + list(ld)
    if breadcrumbs:
        lds.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': abs_url(ol, p)} for i, (n, p) in enumerate(breadcrumbs)]})
    ld_html = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False, separators=(",", ":"))}</script>' for x in lds)
    to = T(ol)
    ro = dict(lang=ol, root=R, whatsapp=WHATSAPP, endpoint=FORM_ENDPOINT, endpointFormat=FORM_FORMAT, form=form_strings(ol),
              i18n=dict(count=to['search_count'], other=to['search_other_lang'], days=TR.text_or_en(P(lang)['kd_days'], ol) if OUT else P(lang)['kd_days'],
                        today=TR.text_or_en(P(lang)['kd_today'], ol) if OUT else P(lang)['kd_today'],
                        past=TR.text_or_en(P(lang)['kd_past'], ol) if OUT else P(lang)['kd_past'],
                        shown=(TR.text_or_en('Articles shown:', ol) if OUT else ('عدد المقالات المعروضة:' if lang == 'ar' else 'Articles shown:')) + ' '),
              search=[ol] + [x for x in ('ar', 'en') if x != ol][:1 if OUT else 2])
    fonts = ('<link rel="preload" href="{R}assets/fonts/plex-arabic-400.woff2" as="font" type="font/woff2" crossorigin>'
             '<link rel="preload" href="{R}assets/fonts/plex-arabic-700.woff2" as="font" type="font/woff2" crossorigin>') if info['dir'] == 'rtl' and ol == 'ar' else \
        '<link rel="preload" href="{R}assets/fonts/plex-latin-400.woff2" as="font" type="font/woff2" crossorigin>'
    fonts = fonts.replace('{R}', R)
    robots_tag = f'<meta name="robots" content="{robots}">' if robots else ''
    loc_alt = ''.join(f'<meta property="og:locale:alternate" content="{LANGS[l]["og"]}">' for l in alts if l != ol)
    doc = f'''<!DOCTYPE html>
<html lang="{info["html"]}" dir="{info["dir"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>(function(d){{d.classList.add('js');try{{var t=localStorage.getItem('ro-theme');if(t&&t!=='classic')d.setAttribute('data-theme',t);var a=JSON.parse(localStorage.getItem('ro-a11y')||'{{}}');Object.keys(a).forEach(function(k){{if(k==='font'){{if(a.font!==1)d.style.setProperty('--a11y-scale',a.font)}}else if(a[k])d.classList.add('a11y-'+k)}})}}catch(e){{}}}})(document.documentElement)</script>
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{robots_tag}<link rel="canonical" href="{url}">
{hl}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{E(t["brand"])}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:locale" content="{info["og"]}">{loc_alt}
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#102C54">
<link rel="icon" href="{R}assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{R}assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{R}assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://images.unsplash.com" crossorigin>
{fonts}
<link rel="stylesheet" href="{R}assets/css/site.css?v={ASSET_V["css"]}">
{ld_html}
</head>
<body class="lang-{ol}">
{header(lang, path, R, nav_key)}
<!--keep-->{mt_banner(ol, path, R)}<!--/keep-->
<main id="main" tabindex="-1">
{body}
</main>
{footer(lang, R)}
{search_dialog(lang, R)}
<script>window.RO={json.dumps(ro, ensure_ascii=False)};</script>
<script src="{R}assets/js/site.js?v={ASSET_V["js"]}" defer></script>
</body>
</html>
'''
    return localize_doc(doc, ol) if OUT else doc.replace('<!--keep-->', '').replace('<!--/keep-->', '')


DH_EN = re.compile(r'AED[ \u00a0]?(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)((?:[ \u00a0]?(?:m|bn)|[ \u00a0](?:million|billion))\b)?')
DH_AR = re.compile(r'(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)((?:[ \u00a0](?:مليون|مليار|ألف))?)[ \u00a0]درهم(?:اً|ا)?')


def dirham_prose(html_text, lang):
    """Show dirham amounts written in the page text with the official Dirham symbol (owner's request, Dec 2026).
    Only visible text inside <main> changes; titles, meta tags, structured data and attributes keep "AED"/"درهم"."""
    if lang not in ('ar', 'en') or '<main' not in html_text:
        return html_text
    a = html_text.index('<main'); b = html_text.rindex('</main>')
    label = E(PKG_UI[lang]['currency'])
    sym = f'<span class="dh" role="img" aria-label="{label}"></span>'

    def en(m):
        return f'<span class="money money--inline" dir="ltr">{sym}<span class="money-n">{m.group(1)}{m.group(2) or ""}</span></span>'

    def ar(m):
        if m.group(2):  # "50 مليون درهم": number and word stay in Arabic order, the symbol takes the place of "درهم"
            return f'<span class="money money--inline money--words" dir="rtl"><span class="money-n">{m.group(1)}{m.group(2)}</span>{sym}</span>'
        return f'<span class="money money--inline" dir="ltr">{sym}<span class="money-n">{m.group(1)}</span></span>'

    parts = re.split(r'(<[^>]+>)', html_text[a:b])
    skip = 0
    for i, part in enumerate(parts):
        if part.startswith('<'):
            tag = re.match(r'</?\s*([a-zA-Z0-9]+)', part)
            name = tag.group(1).lower() if tag else ''
            if name in ('script', 'style', 'textarea', 'select', 'title'):
                skip += -1 if part.startswith('</') else (0 if part.endswith('/>') else 1)
            continue
        if skip or not part.strip():
            continue
        parts[i] = (DH_EN if lang == 'en' else DH_AR).sub(en if lang == 'en' else ar, part)
    return html_text[:a] + ''.join(parts) + html_text[b:]


PAGE_TEXT = {}


def write_page(lang, path, html_text):
    lang = OUT or lang
    html_text = dirham_prose(html_text, lang)
    if OUT:
        m = BeautifulSoup(html_text[html_text.index('<main'):html_text.rindex('</main>') + 7], 'html.parser')
        for f in m.find_all(['form', 'nav', 'script', 'style']):
            f.decompose()
        PAGE_TEXT[(lang, path)] = m.get_text(' ', strip=True)
    out = ROOT / lang / path / 'index.html' if path else ROOT / lang / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_text)
    PAGES_OUT.append(dict(lang=lang, path=path))


def add_search(lang, path, title, desc, kind, extra=''):
    if OUT:
        lang = OUT
        title, desc, kind = TR.text_or_en(title, lang), TR.text_or_en(desc, lang), TR.text_or_en(kind, lang)
        extra = PAGE_TEXT.get((lang, path), '')
    SEARCH[lang].append(dict(t=title, u=f'{lang}/{path}', d=desc[:220], k=kind, x=extra[:1500]))


# ----------------------------------------------------------------------------- JSON-LD constants
ORG_LD = {
    '@context': 'https://schema.org', '@type': ['Organization', 'ProfessionalService'], '@id': f'{SITE_URL}/#organization',
    'name': 'Road One Tax Consultancy', 'alternateName': 'روود ون للإستشارات الضريبية', 'url': f'{SITE_URL}/',
    'logo': f'{SITE_URL}/assets/img/logo.png', 'image': f'{SITE_URL}/assets/img/og-en.png',
    'description': 'Tax and accounting advisory for businesses and entrepreneurs in the UAE: VAT, Corporate Tax, Excise Tax, Domestic Minimum Top-up Tax, e-invoicing readiness, accounting and financial reporting.',
    'slogan': 'A Clearer Path to Better Tax Compliance.',
    'address': {'@type': 'PostalAddress', 'addressLocality': 'Abu Dhabi', 'addressCountry': 'AE'},
    'areaServed': {'@type': 'Country', 'name': 'United Arab Emirates'},
    'knowsAbout': ['UAE Value Added Tax (VAT)', 'UAE Corporate Tax', 'UAE Excise Tax', 'UAE Domestic Minimum Top-up Tax', 'UAE e-invoicing',
                   'Tax registration', 'Tax returns', 'Tax compliance review', 'Accounting and bookkeeping', 'Financial reporting', 'Accounting system selection'],
    'knowsLanguage': ['ar', 'en'], 'sameAs': [INSTAGRAM], 'email': EMAIL, 'telephone': PHONE,
    'openingHoursSpecification': [{'@type': 'OpeningHoursSpecification', 'dayOfWeek': [f'https://schema.org/{d}' for d in ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday')], 'opens': '08:00', 'closes': '18:00'}],
}
WEBSITE_LD = {'@context': 'https://schema.org', '@type': 'WebSite', '@id': f'{SITE_URL}/#website', 'url': f'{SITE_URL}/', 'name': 'Road One Tax Consultancy',
              'alternateName': 'روود ون للإستشارات الضريبية', 'inLanguage': ['ar', 'en'], 'publisher': {'@id': f'{SITE_URL}/#organization'},
              'potentialAction': {'@type': 'SearchAction', 'target': f'{SITE_URL}/en/search/?q={{q}}', 'query-input': 'required name=q'}}


# ----------------------------------------------------------------------------- shared blocks
def page_hero(lang, R, crumbs, h1, lead, kicker='', ic=None, img=None):
    L = R + lang + '/'
    t = T(lang)
    items = []
    for i, (name, p) in enumerate(crumbs):
        if i == len(crumbs) - 1:
            items.append(f'<li><span aria-current="page">{E(name)}</span></li>')
        else:
            items.append(f'<li><a href="{L}{p}">{E(name)}</a></li>')
    bc = f'<nav class="breadcrumbs" aria-label="{E(t["breadcrumb"])}"><ol>{"".join(items)}</ol></nav>'
    k = f'<p class="eyebrow">{E(kicker)}</p>' if kicker else ''
    media = f'<div class="ph-media" aria-hidden="true">{picture(img, "", "ph-img", widths=(640, 1024, 1600, 2000))}</div>' if img else ''
    icon_html = f'<div class="page-hero-icon">{icon(ic)}</div>' if ic and not img else ''
    return f'''<section class="page-hero page-hero--x{" page-hero--img" if img else ""}">{media}
  <div class="container page-hero-grid"><div class="page-hero-main">{bc}{k}<h1>{E(h1)}</h1>{f'<p class="lead">{E(lead)}</p>' if lead else ''}</div>{icon_html}</div>
</section>'''


LEGACY_HOME = {}


def legacy_soup(lang, rel):
    p = LEG / lang / (rel.strip('/') or '_home') / 'main.html'
    return BeautifulSoup(p.read_text(), 'html.parser')


def legacy_section(lang, cls):
    key = (lang, cls)
    if key not in LEGACY_HOME:
        s = legacy_soup(lang, '')
        sec = s.find('section', class_=cls)
        LEGACY_HOME[key] = str(sec) if sec else ''
    return LEGACY_HOME[key]


def rebase(html_s, R):
    """Point the original relative links (../../ar/...) at the right depth for the page using them."""
    return re.sub(r'(href|src)="(?:\.\./)+(ar|en|assets)/', lambda m: f'{m.group(1)}="{R}{m.group(2)}/', html_s)


def cta_band(lang, R, service_slug=None):
    """The original enquiry band (with form) from the legacy services hub, service preselected."""
    s = legacy_soup(lang, 'services/')
    sec = s.find('section', class_='cta-band')
    if not sec.get('id'):
        sec['id'] = 'enquire'
    return rebase(fix_forms(str(sec), lang, preselect=service_slug), R)


def service_options(lang, preselect=None):
    opts = [f'<option value="">{"اختر…" if lang == "ar" else "Choose…"}</option>']
    for g in GROUPS:
        inner = ''.join(f'<option value="{E(s[lang]["title"])}"{" selected" if s["slug"] == preselect else ""}>{E(s[lang]["title"])}</option>' for s in SERVICES if s['group'] == g['key'])
        opts.append(f'<optgroup label="{E(g[lang]["title"])}">{inner}</optgroup>')
    if lang in FULL:
        inner = ''.join(f'<option value="{E(n)}"{" selected" if preselect == pk["id"] and i == 0 else ""}>{E(n)}</option>'
                        for pk in PACKAGES for i, (n, *_r) in enumerate(all_plans(pk, lang)))
        opts.append(f'<optgroup label="{E(PKG_UI[lang]["group"])}">{inner}</optgroup>')
    opts.append(f'<option value="{E(P(lang)["form_service_other"])}">{E(P(lang)["form_service_other"])}</option>')
    return ''.join(opts)


def fix_forms(html_s, lang, preselect=None):
    soup = BeautifulSoup(html_s, 'html.parser')
    for sel in soup.find_all('select', attrs={'name': 'service'}):
        sel.clear()
        sel.append(BeautifulSoup(service_options(lang, preselect), 'html.parser'))
    for form in soup.find_all('form', attrs={'data-enquiry-form': True}):
        if form.find(attrs={'name': 'company_website'}):
            continue
        hp = BeautifulSoup(f'<div class="hp" aria-hidden="true"><label>{E(P(lang)["honeypot"])}<input type="text" name="company_website" tabindex="-1" autocomplete="off"></label></div>', 'html.parser')
        form.insert(0, hp)
    return str(soup)


def fix_svg_case(s):
    for a, b in (('viewbox=', 'viewBox='), ('preserveaspectratio=', 'preserveAspectRatio='), ('lineargradient', 'linearGradient'),
                 ('gradientunits=', 'gradientUnits='), ('gradienttransform=', 'gradientTransform=')):
        s = s.replace(a, b)
    return s


def src_link(key, lang, cls='src-link'):
    url, name = src_of(key, lang if lang in FULL else 'en')
    return f'<a class="{cls}" href="{E(url)}" rel="noopener" target="_blank">{E(name)}{icon("ext", "icon icon-sm")}<span class="sr-only"> ({E(T(lang)["ext"])})</span></a>'


# ----------------------------------------------------------------------------- timeline + key dates blocks
def timeline_block(lang, R, compact=False):
    L = R + lang + '/'
    t = T(lang)
    full = lang in FULL
    nodes, panels = [], []
    for i, x in enumerate(TAXES):
        if full:
            name, start, tag = x[lang]['name'], x[lang]['start_txt'], x[lang]['tagline']
            href = f'{L}taxes/{x["slug"]}/'
        else:
            name, start = INTL[lang]['taxes'][i]
            tag = ''
            href = f'{R}en/taxes/{x["slug"]}/'
        year = x['start'][:4]
        nodes.append(f'<li class="tl-node" style="--i:{i}"><button type="button" class="tl-btn" role="tab" id="tl-t{i}" aria-controls="tl-p{i}" aria-selected="{"true" if i == len(TAXES) - 1 else "false"}" tabindex="{0 if i == len(TAXES) - 1 else -1}">'
                     f'<span class="tl-year">{year}</span><span class="tl-dot" aria-hidden="true">{icon(x["icon"])}</span><span class="tl-name">{E(name)}</span></button></li>')
        ms = ''
        if full:
            ms = '<ol class="tl-ms">' + ''.join(f'<li><span class="tl-ms-d">{E(d)}</span><span>{E(txt)}</span></li>' for d, txt in x[lang]['milestones']) + '</ol>'
        panels.append(f'<div class="tl-panel" role="tabpanel" id="tl-p{i}" aria-labelledby="tl-t{i}" data-tl-panel>'
                      f'<div class="tl-panel-head"><p class="tl-start">{icon("calendar", "icon icon-sm")}<span>{E(start)}</span></p><h3>{E(name)}</h3>{f"<p>{E(tag)}</p>" if tag else ""}</div>{ms}'
                      f'<a class="link-arrow" href="{href}"{" hreflang=en" if not full else ""}>{E(t["learn_more"])} {dirarrow(lang)}</a></div>')
    note = P(lang)['timeline_note'] if full else ''
    return f'''<div class="tline" data-timeline>
  <div class="tl-rail"><span class="tl-progress" aria-hidden="true"></span><ol class="tl-nodes" role="tablist" aria-label="{E(P(lang)["timeline_h"] if full else INTL[lang]["timeline_h"])}">{"".join(nodes)}</ol></div>
  <div class="tl-panels">{"".join(panels)}</div>
  {f'<p class="small muted tl-note">{E(note)}</p>' if note else ''}
</div>'''


def kd_tax_name(kd, lang):
    if kd['id'].startswith('einv'):
        return FEATURES[0][lang]['tag']
    return TAX[kd['tax']][lang]['name']


SECTION_BG = {  # owner request (20 Dec 2026): photo backgrounds behind the About, Updates and FAQ sections of the home page
    'approach': '1758518731706-be5d5230e5a5', 'updates': '1585829365295-ab7cd400c167', 'faq': '1665789318391-6057c533005e',
    'library_hero': '1767972463877-b64ba4283cd0'}

# owner request (20 Dec 2026): every inner page header carries a clearly visible photo (about, updates, FAQ, library ...)
PAGE_HERO_IMG = {
    'about/': '1638198962699-d2bd67f81ba5', 'faq/': '1665789318391-6057c533005e', 'updates/': '1585829365295-ab7cd400c167',
    'key-dates/': '1435527173128-983b87201f4d', 'contact/': '1758518730384-be3d205838e8', 'book-consultation/': '1758518730151-cf64fddb4f0a',
    'industries/': '1661630802951-9bf877543041', 'insights/': '1762427354397-854a52e0ded7', 'privacy/': '1611095790444-1dfa35e37b52',
    'terms/': '1611095790444-1dfa35e37b52'}
PAGE_HERO_DEFAULT = '1758691737568-a1572060ce5a'


def page_hero_img(rel):
    if rel in PAGE_HERO_IMG:
        return PAGE_HERO_IMG[rel]
    top = rel.split('/')[0] + '/'
    return PAGE_HERO_IMG.get(top, PAGE_HERO_DEFAULT)


def legacy_hero_photo(body, rel):
    """Turn a legacy plain page header into the photo header used by generated pages."""
    if '<section class="page-hero">' not in body:
        return body
    media = f'<div class="ph-media" aria-hidden="true">{picture(page_hero_img(rel), "", "ph-img", widths=(640, 1024, 1600, 2000))}</div>'
    return body.replace('<section class="page-hero">', f'<section class="page-hero page-hero--img">{media}', 1)


def with_bg(section_html, key):
    """Give a section a soft photo background (decorative, under a paper-coloured veil so text keeps its contrast)."""
    pid = SECTION_BG[key]
    style = f' style="--bg-sm:url(\'{img_url(pid, 900)}\');--bg-lg:url(\'{img_url(pid, 1920)}\')"'
    return re.sub(r'<section([^>]*?)class="section ', lambda m: f'<section{m.group(1)}{style} class="section has-bg ', section_html, count=1)


def keydates_cards(lang, R, limit=4):
    p = P(lang)
    fixed = sorted([k for k in KEY_DATES if k['kind'] == 'fixed'], key=lambda k: k['date'])
    lis = []
    for k in fixed:
        past = dt.date.fromisoformat(k['date']) < TODAY
        lis.append(f'<li class="kd-card" data-kd-date="{k["date"]}"{" hidden" if past else ""}><time datetime="{k["date"]}" class="kd-date">'
                   f'<span class="kd-day">{dt.date.fromisoformat(k["date"]).day}</span><span class="kd-my">{E(fmt_date(k["date"], lang).split(" ", 1)[1])}</span></time>'
                   f'<div><p class="kd-tax">{E(kd_tax_name(k, lang))}</p><h3>{E(k[lang]["name"])}</h3><p class="small muted">{E(k[lang]["desc"])}</p>'
                   f'<p class="kd-left" data-kd-left></p><span class="kd-bar" aria-hidden="true"><i></i></span></div></li>')
    return f'<ul class="kd-cards" data-kd-list data-kd-limit="{limit}">{"".join(lis)}</ul>'


# ----------------------------------------------------------------------------- pages: services
def service_card(lang, R, s, h='h3'):
    L = R + lang + '/'
    d = s[lang]
    return (f'<li class="svc-card reveal"><a href="{L}services/{s["slug"]}/"><span class="svc-ic">{icon(s["icon"])}</span>'
            f'<{h} class="svc-t">{E(d["title"])}</{h}><p class="svc-s">{E(d["summary"])}</p><span class="svc-more">{E(T(lang)["learn_more"])} {dirarrow(lang)}</span></a></li>')


def services_groups(lang, R, h='h3', with_imgs=True):
    out = []
    for g in GROUPS:
        items = [s for s in SERVICES if s['group'] == g['key']]
        cards = ''.join(service_card(lang, R, s, 'h3' if h == 'h2' else 'h4') for s in items)
        img = f'<div class="sg-img">{photo_or_icon(g["img"], g["icon"], "", sizes="(min-width: 1000px) 30vw, 100vw", widths=(480, 800, 1200), ratio=.62)}</div>' if with_imgs else ''
        out.append(f'''<div class="svc-group" id="g-{g["key"]}">
  <div class="sg-head reveal">{img}<div class="sg-txt"><p class="sg-count">{icon(g["icon"])}<span>{E(P(lang)["svc_count"].replace("{n}", str(len(items))))}</span></p>
    <{h}>{E(g[lang]["title"])}</{h}><p>{E(g[lang]["desc"])}</p></div></div>
  <ul class="svc-cards">{cards}</ul>
</div>''')
    return ''.join(out)


def build_services_hub(lang):
    path = 'services/'
    R = depth_prefix(lang, path)
    p, t = P(lang), T(lang)
    crumbs = [(t['home'], ''), (p['svch_h1'], path)]
    body = page_hero(lang, R, crumbs, p['svch_h1'], p['svch_lead'], kicker=t['tagline'], img='1758518730151-cf64fddb4f0a')
    body += f'<section class="section"><div class="container">{services_groups(lang, R, "h2")}</div></section>'
    pu = PKG_UI[lang]
    body += f'<section class="section section--alt" id="packages"><div class="container">{sec_head(pu["teaser_eb"], pu["teaser_h"], pu["teaser_lead"], (f"{R}{lang}/packages/", pu["all"], dirarrow(lang)))}{pkg_cards(lang, R)}</div></section>'
    body += cta_band(lang, R)
    ld = [{'@context': 'https://schema.org', '@type': 'ItemList', 'name': p['svch_h1'], 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'url': abs_url(lang, f'services/{s["slug"]}/'), 'name': s[lang]['title']} for i, s in enumerate(SERVICES)]}]
    write_page(lang, path, layout(lang, path, p['svch_title'], p['svch_desc'], body, nav_key='services', ld=ld, breadcrumbs=crumbs))
    add_search(lang, path, p['svch_h1'], p['svch_lead'], t['nav_services'])


def value_block(lang, s):
    d = s[lang]
    p = P(lang)
    probs = ''.join(f'<li>{icon("flag")}<span>{E(x)}</span></li>' for x in d['problems'])
    outs = ''.join(f'<li>{icon("check")}<span>{E(x)}</span></li>' for x in d['outcomes'])
    return f'''<section class="value-block reveal"><div class="vb-col"><h2 class="h3">{E(p["sp_problems"])}</h2><ul class="vb-list vb-list--p">{probs}</ul></div>
<div class="vb-col"><h2 class="h3">{E(p["sp_outcomes"])}</h2><ul class="vb-list">{outs}</ul></div></section>'''


def related_links(lang, R, s):
    L = R + lang + '/'
    p = P(lang)
    out = ''
    if s.get('tax'):
        x = TAX[s['tax']]
        out += f'<a class="rel-tax" href="{L}taxes/{x["slug"]}/">{icon(x["icon"])}<span><small>{E(p["sp_related_tax"])}</small><strong>{E(x[lang]["name"])}</strong></span>{dirarrow(lang)}</a>'
    return out


def build_legacy_service(lang, s):
    path = f'services/{s["slug"]}/'
    meta = json.loads((LEG / lang / path / 'meta.json').read_text())
    soup = legacy_soup(lang, path)
    main = soup.find(class_='service-main')
    if main is not None:
        main.append(BeautifulSoup(value_block(lang, s), 'html.parser'))
    aside = soup.find(class_='service-aside')
    R = depth_prefix(lang, path)
    if aside is not None and s.get('tax'):
        aside.insert(0, BeautifulSoup(related_links(lang, R, s), 'html.parser'))
    body = fix_forms(fix_svg_case(tr_legacy_urls(str(soup))), lang, preselect=s['slug'])
    ld = json.loads(tr_legacy_urls(json.dumps(meta['ld'], ensure_ascii=False)))
    write_page(lang, path, layout(lang, path, meta['title'], meta['description'], body, nav_key='services', ld=ld))
    add_search(lang, path, s[lang]['title'], s[lang]['summary'], T(lang)['nav_services'], ' '.join(s[lang]['problems'] + s[lang]['outcomes']))


def build_new_service(lang, s):
    path = f'services/{s["slug"]}/'
    R = depth_prefix(lang, path)
    L = R + lang + '/'
    d, p, t = s[lang], P(lang), T(lang)
    g = next(x for x in GROUPS if x['key'] == s['group'])
    crumbs = [(t['home'], ''), (p['svch_h1'], 'services/'), (d['title'], path)]
    body = page_hero(lang, R, crumbs, d['title'], d['summary'], kicker=g[lang]['title'], ic=s['icon'], img=s['img'])
    probs = ''.join(f'<li>{icon("flag")}<span>{E(x)}</span></li>' for x in d['problems'])
    deliv = ''.join(f'<li>{icon("check")}<span>{E(x)}</span></li>' for x in d['deliverables'])
    bens = ''.join(f'<li class="reveal"><h3>{E(a)}</h3><p>{E(b)}</p></li>' for a, b in d['benefits'])
    steps = ''
    if d.get('steps'):
        steps = (f'<section class="svc-steps"><h2>{E(p["sp_steps"])}</h2><ol class="steps-list">' +
                 ''.join(f'<li class="reveal"><span class="step-n">{i + 1:02d}</span><div><h3>{E(a)}</h3><p>{E(b)}</p></div></li>' for i, (a, b) in enumerate(d['steps'])) + '</ol></section>')
    note = f'<aside class="note-box" role="note">{icon("shield")}<div><strong>{E(p["sp_note"])}</strong><p>{E(d["note"])}</p></div></aside>' if d.get('note') else ''
    others = ''.join(f'<li><a href="{L}services/{o["slug"]}/">{icon(o["icon"], "icon icon-sm")}<span>{E(o[lang]["title"])}</span></a></li>'
                     for o in SERVICES if o['group'] == s['group'] and o['slug'] != s['slug'])
    body += f'''<section class="section"><div class="container service-layout service-layout--x">
  <div class="service-main">
    <h2 class="svc-headline">{E(d["headline"])}</h2><p class="lead">{E(d["lead"])}</p>
    <section class="value-block reveal"><div class="vb-col"><h2 class="h3">{E(p["sp_problems"])}</h2><ul class="vb-list vb-list--p">{probs}</ul></div>
      <div class="vb-col"><h2 class="h3">{E(p["sp_deliv"])}</h2><ul class="vb-list">{deliv}</ul></div></section>
    {steps}
    <section><h2>{E(p["sp_value"])}</h2><ul class="benefits">{bens}</ul></section>
    {note}
  </div>
  <aside class="service-aside">
    {related_links(lang, R, s)}
    <div class="next-panel"><h2>{E(p["sp_cta_h"])}</h2><p>{E(p["sp_cta_p"])}</p><div class="btn-row"><a class="btn btn-gold" href="#enquire">{E(d["cta"])}</a>
      <a class="btn btn-outline" href="https://wa.me/{WHATSAPP}" rel="noopener" target="_blank">{icon("wa")}<span>{E(p["whatsapp_cta"])}</span></a></div></div>
    <nav class="other-svc" aria-label="{E(p["sp_other"])}"><h2 class="h3">{E(p["sp_other"])}</h2><ul>{others}</ul></nav>
  </aside>
</div></section>'''
    body += cta_band(lang, R, s['slug'])
    ld = [{'@context': 'https://schema.org', '@type': 'Service', '@id': abs_url(lang, path) + '#service', 'name': d['title'], 'description': d['summary'],
           'serviceType': d['title'], 'provider': {'@id': f'{SITE_URL}/#organization'}, 'areaServed': {'@type': 'Country', 'name': 'United Arab Emirates'},
           'inLanguage': LANGS[lang]['html'], 'url': abs_url(lang, path)}]
    write_page(lang, path, layout(lang, path, f'{d["title"]} | {t["brand"] if lang == "ar" else "Road One"}', d['summary'] + ' ' + d['lead'][:90], body,
                                  nav_key='services', ld=ld, breadcrumbs=crumbs))
    add_search(lang, path, d['title'], d['summary'], t['nav_services'], ' '.join([d['lead']] + d['problems'] + d['deliverables']))


# ----------------------------------------------------------------------------- pages: taxes
def build_taxes_hub(lang):
    path = 'taxes/'
    R = depth_prefix(lang, path)
    L = R + lang + '/'
    p, t = P(lang), T(lang)
    crumbs = [(t['home'], ''), (p['taxh_h1'], path)]
    body = page_hero(lang, R, crumbs, p['taxh_h1'], p['taxh_lead'], kicker=t['tagline'], img='1661630802951-9bf877543041')
    cards = ''.join(f'''<li class="tax-card reveal"><a href="{L}taxes/{x["slug"]}/">{photo_or_icon(x["img"], x["icon"], "tax-img", sizes="(min-width: 900px) 25vw, 100vw", widths=(400, 700, 1000), ratio=.6)}
  <div class="tax-body"><p class="tax-start">{icon("calendar", "icon icon-sm")}<span>{E(x[lang]["start_txt"])}</span></p><h2 class="h3">{E(x[lang]["name"])}</h2><p>{E(x[lang]["tagline"])}</p>
  <span class="svc-more">{E(t["learn_more"])} {dirarrow(lang)}</span></div></a></li>''' for x in TAXES)
    body += f'''<section class="section"><div class="container">
  <div class="section-head"><div><p class="eyebrow">{E(t["nav_taxes"])}</p><h2>{E(p["timeline_h"])}</h2><p class="lead">{E(p["timeline_note"])}</p></div></div>
  {timeline_block(lang, R)}
</div></section>
<section class="section section--alt"><div class="container"><ul class="tax-cards">{cards}</ul>
  <p class="kd-link"><a class="btn btn-outline" href="{L}key-dates/">{icon("calendar")}<span>{E(t["nav_keydates"])}</span></a></p></div></section>'''
    body += cta_band(lang, R)
    write_page(lang, path, layout(lang, path, p['taxh_title'], p['taxh_desc'], body, nav_key='taxes', breadcrumbs=crumbs))
    add_search(lang, path, p['taxh_h1'], p['taxh_lead'], t['nav_taxes'], ' '.join(x[lang]['name'] for x in TAXES))


def build_tax(lang, x, i):
    path = f'taxes/{x["slug"]}/'
    R = depth_prefix(lang, path)
    L = R + lang + '/'
    d, p, t = x[lang], P(lang), T(lang)
    crumbs = [(t['home'], ''), (p['taxh_h1'], 'taxes/'), (d['name'], path)]
    body = page_hero(lang, R, crumbs, d['name'], d['tagline'], kicker=f'{p["tp_applies"]}: {d["start_txt"]}', ic=x['icon'], img=x['img'])
    toc, secs = [], []
    for j, (h, paras) in enumerate(d['sections']):
        sid = f's{j + 1}'
        toc.append(f'<li><a href="#{sid}">{E(h)}</a></li>')
        inner = ''.join(f'<p>{E(pp)}</p>' if isinstance(pp, str) else '<ul class="dot-list">' + ''.join(f'<li>{E(q)}</li>' for q in pp) + '</ul>' for pp in paras)
        secs.append(f'<section id="{sid}" class="tax-sec reveal"><h2>{E(h)}</h2>{inner}</section>')
    ms = ''.join(f'<li class="reveal"><span class="vt-d">{E(a)}</span><p>{E(b)}</p></li>' for a, b in d['milestones'])
    toc.append(f'<li><a href="#milestones">{E(p["tp_milestones"])}</a></li><li><a href="#help">{E(p["tp_help"])}</a></li>')
    faq = ''
    if d.get('faq'):
        toc.append(f'<li><a href="#faq">{E(p["tp_faq"])}</a></li>')
        faq = (f'<section id="faq" class="tax-sec"><h2>{E(p["tp_faq"])}</h2><div class="faq-list">' +
               ''.join(f'<details class="faq-item"><summary>{E(q)}{icon("chev", "icon faq-chev")}</summary><div class="faq-answer"><p>{E(a)}</p></div></details>' for q, a in d['faq']) +
               '</div></section>')
    srcs = ''.join(f'<li>{src_link(k, lang)}</li>' for k in x['sources'])
    svc = SVC.get(x['service'])
    others = ''.join(f'<li><a href="{L}taxes/{o["slug"]}/">{icon(o["icon"], "icon icon-sm")}<span>{E(o[lang]["name"])}</span></a></li>' for o in TAXES if o['slug'] != x['slug'])
    body += f'''<section class="section"><div class="container tax-layout">
  <aside class="tax-toc"><nav class="toc" aria-label="{E(p["tp_toc"])}"><p class="toc-h">{E(p["tp_toc"])}</p><ol>{"".join(toc)}</ol></nav></aside>
  <div class="tax-main">
    {"".join(secs)}
    <section id="milestones" class="tax-sec"><h2>{E(p["tp_milestones"])}</h2><ol class="vtl">{ms}</ol></section>
    <section id="help" class="tax-sec help-box reveal"><h2>{E(p["tp_help"])}</h2><p>{E(d["help"])}</p>
      <div class="btn-row">{f'<a class="btn btn-primary" href="{L}services/{svc["slug"]}/">{E(svc[lang]["title"])}</a>' if svc else ''}<a class="btn btn-outline" href="{L}book-consultation/">{E(t["cta_book"])}</a></div></section>
    {faq}
    <section class="tax-sec"><h2 class="h3">{E(p["tp_sources"])}</h2><ul class="src-list">{srcs}</ul>
      <p class="small muted">{E(t["last_reviewed"])}: <time datetime="{REVIEWED}">{E(REVIEWED_TXT[lang])}</time>. {E(p["tp_disclaimer"])}</p></section>
    <nav class="other-svc" aria-label="{E(p["tp_other"])}"><h2 class="h3">{E(p["tp_other"])}</h2><ul>{others}</ul></nav>
  </div>
</div></section>'''
    body += cta_band(lang, R)
    ld = [{'@context': 'https://schema.org', '@type': 'Article', '@id': abs_url(lang, path) + '#article', 'headline': d['name'], 'description': d['tagline'],
           'inLanguage': LANGS[lang]['html'], 'dateModified': REVIEWED, 'author': {'@id': f'{SITE_URL}/#organization'}, 'publisher': {'@id': f'{SITE_URL}/#organization'},
           'mainEntityOfPage': abs_url(lang, path), 'citation': [src_of(k, lang)[0] for k in x['sources']]}]
    if d.get('faq'):
        ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in d['faq']]})
    title = f'{d["name"]} {"في الإمارات" if lang == "ar" else "in the UAE"} | {"روود ون" if lang == "ar" else "Road One"}'
    write_page(lang, path, layout(lang, path, title, d['tagline'] + ' ' + d['sections'][0][1][0][:120] if isinstance(d['sections'][0][1][0], str) else d['tagline'], body,
                                  nav_key='taxes', og_type='article', ld=ld, breadcrumbs=crumbs))
    flat = ' '.join(pp if isinstance(pp, str) else ' '.join(pp) for _, ps in d['sections'] for pp in ps)
    add_search(lang, path, d['name'], d['tagline'], t['nav_taxes'], flat)


def build_keydates(lang):
    path = 'key-dates/'
    R = depth_prefix(lang, path)
    L = R + lang + '/'
    p, t = P(lang), T(lang)
    crumbs = [(t['home'], ''), (p['kd_h1'], path)]
    body = page_hero(lang, R, crumbs, p['kd_h1'], p['kd_page_lead'], kicker=t['nav_taxes'], img=PAGE_HERO_IMG['key-dates/'])
    taxes = []
    for k in KEY_DATES:
        n = kd_tax_name(k, lang)
        if n not in taxes:
            taxes.append(n)
    filt = f'<div class="filter kd-filter" role="group" aria-label="{E(p["kd_col_tax"])}" data-kd-filter><button type="button" aria-pressed="true" data-v="">{E(p["kd_all"])}</button>' + \
        ''.join(f'<button type="button" aria-pressed="false" data-v="{E(n)}">{E(n)}</button>' for n in taxes) + '</div>'
    rows = []
    for k in KEY_DATES:
        if k['kind'] == 'fixed':
            due = f'<time datetime="{k["date"]}">{E(fmt_date(k["date"], lang))}</time><span class="kd-badge kd-badge--fixed">{E(p["kd_fixed"])}</span><span class="kd-left" data-kd-left data-kd-date="{k["date"]}"></span>'
        else:
            due = f'<span>{E(k[lang]["rule"])}</span><span class="kd-badge">{E(p["kd_rule"])}</span>'
        rows.append(f'<tr data-kd-tax="{E(kd_tax_name(k, lang))}"><th scope="row">{E(k[lang]["name"])}</th><td>{E(kd_tax_name(k, lang))}</td><td class="kd-due">{due}</td>'
                    f'<td>{E(k[lang]["desc"])}</td><td>{src_link(k["src"], lang)}</td></tr>')
    body += f'''<section class="section"><div class="container">
  <div class="section-head"><div><h2>{E(p["kd_upcoming"])}</h2><p class="lead">{E(p["kd_entity"])}</p></div></div>
  {keydates_cards(lang, R, 0)}
  <p class="kd-none" data-kd-none hidden>{E(p["kd_none"])}</p>
</div></section>
<section class="section section--alt"><div class="container">
  <h2>{E(p["kd_h1"])}</h2>{filt}
  <div class="table-wrap" tabindex="0" role="region" aria-label="{E(p["kd_h1"])}"><table class="kd-table">
    <thead><tr><th scope="col">{E(p["kd_col_name"])}</th><th scope="col">{E(p["kd_col_tax"])}</th><th scope="col">{E(p["kd_col_due"])}</th><th scope="col">{E(p["kd_col_desc"])}</th><th scope="col">{E(p["kd_col_src"])}</th></tr></thead>
    <tbody>{"".join(rows)}</tbody></table></div>
  <p class="small muted">{E(t["last_reviewed"])}: <time datetime="{REVIEWED}">{E(REVIEWED_TXT[lang])}</time>. {E(p["tp_disclaimer"])}</p>
</div></section>'''
    body += cta_band(lang, R)
    write_page(lang, path, layout(lang, path, p['kd_title'], p['kd_desc'], body, nav_key='taxes', breadcrumbs=crumbs))
    add_search(lang, path, p['kd_h1'], p['kd_page_lead'], t['nav_taxes'], ' '.join(k[lang]['name'] + ' ' + k[lang]['desc'] for k in KEY_DATES))


# ----------------------------------------------------------------------------- pages: legislative library (all languages)
def build_library(lang):
    path = LIB_PATH
    R = depth_prefix(lang, path)
    U, t = LIB_UI[lang], T(lang)
    crumbs = [(t['home'], ''), (U['h1'], path)]
    body = page_hero(lang, R, crumbs, U['h1'], U['lead'], kicker=t['nav_taxes'], img=SECTION_BG['library_hero'])
    ext = 'rel="noopener" target="_blank"' + ('' if lang in ('ar', 'en') else ' hreflang="en"')
    toc = ''.join(f'<li><a href="#lib-{g["key"]}">{icon(g["icon"])}<span>{E(g["name"][lang])}</span></a></li>' for g in LIB_GROUPS)
    secs = []
    for g in LIB_GROUPS:
        cards = []
        for it in g['items']:
            extra = f' <span class="lib-pdf">({E(U["pdf"])})</span>' if it.get('pdf') else ''
            cards.append(f'<li class="lib-card reveal"><span class="kd-badge">{E(LIB_KINDS[it["kind"]][lang])}</span><h3>{E(it["t"][lang])}</h3>'
                         f'<p>{E(it["d"][lang])}</p><a class="src-link" href="{lib_link(it["src"], lang)}" {ext}>{icon("file")}<span>{E(U["open"])}</span>{extra}</a></li>')
        secs.append(f'<section class="lib-group" id="lib-{g["key"]}" aria-labelledby="lib-{g["key"]}-h"><div class="lib-head"><span class="lib-ic">{icon(g["icon"])}</span>'
                    f'<h2 id="lib-{g["key"]}-h">{E(g["name"][lang])}</h2></div><ul class="lib-list">{"".join(cards)}</ul></section>')
    # owner (20 Dec 2026): no photo behind the library list (a calculator photo was off-topic); plain, professional surface
    body += f'''<section class="section section--alt lib-page"><div class="container">
  <nav class="lib-toc" aria-label="{E(U["contents"])}"><ul>{toc}</ul></nav>
  {"".join(secs)}
  <div class="lib-all reveal"><div><h2>{E(U["all_h"])}</h2><p>{E(U["all_p"])}</p></div><a class="btn btn-primary" href="{fta_all(lang)}" {ext}>{E(U["all_btn"])}</a></div>
  <p class="small muted lib-note">{E(U["reviewed"])}. {E(U["note"])}</p>
</div></section>'''
    body += cta_band(lang, R) if lang in FULL else intl_cta(lang, R)
    write_page(lang, path, layout(lang, path, U['title'], U['desc'], body, nav_key='library', breadcrumbs=crumbs))
    add_search(lang, path, U['h1'], U['desc'], t['nav_taxes'], ' '.join(it['t'][lang] for g in LIB_GROUPS for it in g['items']))


# ----------------------------------------------------------------------------- pages: packages & pricing
def money(n, lang, cls=''):
    """A price with the official UAE Dirham symbol (CBUAE guideline: symbol to the left of the numerals, same height
    and weight, never together with 'AED'). The symbol is announced to screen readers as the currency name."""
    return (f'<span class="money{" " + cls if cls else ""}" dir="ltr"><span class="dh" role="img" aria-label="{E(PKG_UI[lang]["currency"])}"></span>'
            f'<span class="money-n" data-n="{n}">{n:,}</span></span>')


def money_text(text, lang):
    """Escape a sentence and show its dirham amounts ("AED 1,000" / "1,000 درهم") with the Dirham symbol."""
    pat = r'AED (\d{1,3}(?:,\d{3})*)' if lang == 'en' else r'(\d{1,3}(?:,\d{3})*) درهم'
    return re.sub(pat, lambda m: money(int(m.group(1).replace(',', '')), lang, 'money--inline'), E(text))


def pkg_price_html(n, per, lang):
    u = PER[lang][per]
    return f'<span class="pk-price">{money(n, lang)}</span>{f"<span class=pk-per>{E(u)}</span>" if u else ""}'


def pkg_list(items, cls='check-list'):
    return f'<ul class="{cls}">' + ''.join(f'<li>{icon("check", "icon icon-sm")}<span>{E(x)}</span></li>' for x in items) + '</ul>'


def pkg_cell(v, lang, hi=False, col=0):
    u = PKG_UI[lang]
    c = f' data-col="{col}"' + (' class="is-hi"' if hi else '')
    if v is True:
        return f'<td{c}><span class="pm-ic pm-ic--yes">{icon("check")}</span><span class="sr-only">{E(u["yes"])}</span></td>'
    if v is False:
        return f'<td{c}><span class="pm-ic pm-ic--no">{icon("x")}</span><span class="sr-only">{E(u["no"])}</span></td>'
    return f'<td{c}><span class="pm-v"><bdi>{E(v)}</bdi></span></td>'


def pkg_cards(lang, R, h='h3'):
    u = PKG_UI[lang]
    L = R + lang + '/'
    out = []
    for pk in PACKAGES:
        d = pk[lang]
        out.append(f'<li class="pk-card reveal"><a href="{L}packages/#{pk["id"]}"><span class="pk-ic">{icon(pk["icon"])}</span><{h}>{E(d["title"])}</{h}>'
                   f'<p>{E(d["lead"])}</p><p class="pk-from"><span>{E(u["from_"])}</span> <strong>{money(pk["from_price"], lang)}</strong></p>'
                   f'<span class="link-arrow">{E(T(lang)["learn_more"])} {dirarrow(lang)}</span></a></li>')
    return '<ul class="pk-cards">' + ''.join(out) + '</ul>'


def pkg_plan(pk, j, lang):
    """One pricing card. The last of several plans is the most complete one and is featured."""
    u = PKG_UI[lang]
    pl = pk['plans'][j]
    n = len(pk['plans'])
    hi = n > 1 and j == n - 1
    badge = f'<p class="pk-badge">{icon("spark", "icon icon-sm")}<span>{E(u["badge"])}</span></p>' if hi else ''
    feats = ''
    if 'matrix' in pk:
        intro, rows = plan_highlights(pk, j, lang)
        shown, extra = rows[:5], len(rows) - 5
        items = ''.join(f'<li>{icon("check", "icon icon-sm")}<span>{E(lab)}{f": <strong><bdi>{E(v)}</bdi></strong>" if v else ""}</span></li>' for lab, v in shown)
        more = f'<a class="pk-more" href="#{pk["id"]}-cmp">{E(u["more"].format(n=extra))}</a>' if extra > 0 else ''
        feats = f'<div class="pk-feats"><p class="pk-feats-h">{E(intro)}</p><ul class="pk-incl">{items}</ul>{more}</div>'
    per = PER[lang][pl['per']]
    return (f'<li class="pk-plan{" pk-plan--hi" if hi else ""} reveal" data-col="{j}">{badge}'
            f'<h3 class="pk-plan-name">{E(pl["name"][lang])}</h3>'
            f'<p class="pk-price-row"><span class="pk-price">{money(pl["price"], lang)}</span>{f"<span class=pk-per>{E(per)}</span>" if per else ""}</p>'
            f'<p class="pk-time">{icon("clock", "icon icon-sm")}<span>{E(u["time"])}: {E(pl["time"][lang])}</span></p>{feats}'
            f'<a class="btn btn-block {"btn-gold" if hi or n == 1 else "btn-outline"}" href="#enquire" data-pick-service="{E(all_plans(pk, lang)[j][0])}">'
            f'<span>{E(u["choose"])}</span>{dirarrow(lang)}</a></li>')


def pkg_matrix(pk, lang):
    u = PKG_UI[lang]
    d = pk[lang]
    n = len(pk['plans'])
    ths = ''.join(f'<th scope="col" data-col="{j}"{" class=is-hi" if j == n - 1 else ""}><span class="pm-name">{E(pl["name"][lang])}</span>'
                  f'<span class="pm-price">{money(pl["price"], lang)}</span></th>' for j, pl in enumerate(pk['plans']))
    rows = ''.join(f'<tr><th scope="row">{E(lab[lang])}</th>{"".join(pkg_cell(v, lang, j == n - 1, j) for j, v in enumerate(vals))}</tr>' for lab, vals in pk['matrix'])
    cols = '<col class="pm-col-feat">' + ''.join(f'<col class="pm-col-plan{" is-hi" if j == n - 1 else ""}">' for j in range(n))
    return (f'<h3 class="pk-sub" id="{pk["id"]}-cmp">{E(u["features"])}</h3><div class="table-wrap pm-wrap" tabindex="0" role="region" aria-label="{E(u["features"])}: {E(d["title"])}">'
            f'<table class="pm-table pm-table--{n} reveal"><colgroup>{cols}</colgroup><thead><tr><th scope="col" class="pm-feat-h">{E(u["feature"])}</th>{ths}</tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def build_packages(lang):
    path = 'packages/'
    R = depth_prefix(lang, path)
    L = R + lang + '/'
    t, u = T(lang), PKG_UI[lang]
    crumbs = [(t['home'], ''), (t['nav_services'], 'services/'), (u['h1'], path)]
    body = page_hero(lang, R, crumbs, u['h1'], u['lead'], kicker=u['kicker'], ic='tag')
    rows = []
    for pk in PACKAGES:
        for n, price, per, tm in all_plans(pk, lang):
            rows.append(f'<tr><th scope="row"><a href="#{pk["id"]}">{E(n)}</a></th><td data-label="{E(u["col_fee"])}">{pkg_price_html(price, per, lang)}</td>'
                        f'<td data-label="{E(u["col_time"])}">{icon("clock", "icon icon-sm")}<span>{E(tm)}</span></td></tr>')
    body += f"""<section class="section"><div class="container">
  <div class="section-head section-head--solo reveal"><div><p class="eyebrow">{E(u["kicker"])}</p><h2>{E(u["overview_h"])}</h2></div></div>
  <div class="table-wrap" tabindex="0" role="region" aria-label="{E(u["overview_h"])}"><table class="kd-table pk-table reveal">
    <thead><tr><th scope="col">{E(u["col_service"])}</th><th scope="col">{E(u["col_fee"])}</th><th scope="col">{E(u["col_time"])}</th></tr></thead>
    <tbody>{"".join(rows)}</tbody></table></div>
  <p class="small muted pk-note">{E(u["note"])}</p>
</div></section>"""
    offers = []
    for i, pk in enumerate(PACKAGES):
        d = pk[lang]
        alt = ' section--alt' if i % 2 == 0 else ''
        parts = [f'<div class="pk-head reveal"><span class="pk-ic">{icon(pk["icon"])}</span><div><h2 id="{pk["id"]}-h">{E(d["title"])}</h2><p class="lead">{E(d["lead"])}</p></div></div>']
        if 'plans' in pk:
            plans = ''.join(pkg_plan(pk, j, lang) for j in range(len(pk['plans'])))
            parts.append(f'<ul class="pk-plans pk-plans--{len(pk["plans"])}" data-plans>{plans}</ul>')
        if 'matrix' in pk:
            parts.append(pkg_matrix(pk, lang))
        if 'subs' in pk:
            subs = []
            for sb in pk['subs']:
                x = sb[lang]
                subs.append(f'<li class="pk-subcard reveal"><div class="pk-sub-top"><div><h3>{E(x["name"])}</h3><p>{E(x["text"])}</p></div>'
                            f'<div class="pk-sub-price"><p class="pk-price-row">{pkg_price_html(sb["price"], sb["per"], lang)}</p><p class="pk-time">{icon("clock", "icon icon-sm")}<span>{E(sb["time"][lang])}</span></p>'
                            f'<a class="btn btn-outline btn-block" href="#enquire" data-pick-service="{E(x["name"])}"><span>{E(u["choose"])}</span>{dirarrow(lang)}</a></div></div>'
                            f'<div class="pk-cols"><div><h4>{E(u["req"])}</h4>{pkg_list(x["req"])}</div><div><h4>{E(u["out"])}</h4>{pkg_list(x["out"])}</div></div></li>')
            parts.append(f'<ul class="pk-subs">{"".join(subs)}</ul>')
        cols = []
        if d.get('scope'):
            cols.append(f'<div><h3 class="pk-sub">{E(u["scope"])}</h3>{pkg_list(d["scope"])}</div>')
        if d.get('req'):
            cols.append(f'<div><h3 class="pk-sub">{E(u["req"])}</h3>{pkg_list(d["req"])}</div>')
        if d.get('out'):
            cols.append(f'<div><h3 class="pk-sub">{E(u["out"])}</h3>{pkg_list(d["out"])}</div>')
        if cols:
            parts.append(f'<div class="pk-cols pk-cols--{len(cols)} reveal">{"".join(cols)}</div>')
        if d.get('notice'):
            src = f' <a href="{pk["src"]}" rel="noopener" target="_blank">{E(t["source"])}{icon("ext", "icon icon-sm")}</a>' if pk.get('src') else ''
            parts.append(f'<p class="pk-notice reveal" role="note">{icon("bell", "icon icon-sm")}<span>{money_text(d["notice"], lang)}{src}</span></p>')
        offers.append(f'<section class="section pk-sec{alt}" id="{pk["id"]}" aria-labelledby="{pk["id"]}-h"><div class="container">{"".join(parts)}</div></section>')
    body += ''.join(offers)
    body += cta_band(lang, R)
    offers_ld = []
    for pk in PACKAGES:
        for n, price, per, tm in all_plans(pk, lang):
            offers_ld.append({'@type': 'Offer', 'name': n, 'price': str(price), 'priceCurrency': 'AED', 'url': abs_url(lang, path) + '#' + pk['id'],
                              'seller': {'@id': f'{SITE_URL}/#organization'}})
    ld = [{'@context': 'https://schema.org', '@type': 'OfferCatalog', 'name': u['h1'], 'url': abs_url(lang, path), 'itemListElement': offers_ld}]
    write_page(lang, path, layout(lang, path, u['title'], u['desc'], body, nav_key='services', ld=ld, breadcrumbs=crumbs))
    extra = ' '.join(pk[lang]['title'] + ' ' + pk[lang]['lead'] for pk in PACKAGES)
    add_search(lang, path, u['h1'], u['lead'], t['nav_services'], extra)
    for pk in PACKAGES:
        add_search(lang, path + '#' + pk['id'], pk[lang]['title'], pk[lang]['lead'], u['group'])


# ----------------------------------------------------------------------------- pages: updates
def feature_cards(lang, R, n=None):
    L = R + lang + '/'
    t = T(lang)
    out = []
    for i, f in enumerate(FEATURES[:n] if n else FEATURES):
        d = f[lang]
        cls = 'ft-card ft-card--lead' if f.get('priority') else 'ft-card'
        out.append(f'''<li class="{cls} reveal"><a href="{L}{f["href"]}">{photo_or_icon(f["img"], f.get("icon"), "ft-img", sizes="(min-width: 900px) 50vw, 100vw", widths=(480, 800, 1200), ratio=.56 if f.get("priority") else .6)}
  <div class="ft-body">{f'<p class="ft-flag">{icon("spark", "icon icon-sm")}<span>{E(P(lang)["upd_featured"])}</span></p>' if f.get("priority") else ''}<p class="article-cat">{E(d["tag"])}</p><h3>{E(d["title"])}</h3><p>{E(d["text"])}</p>
  <span class="svc-more">{E(t["read_more"])} {dirarrow(lang)}</span></div></a></li>''')
    return f'<ul class="ft-grid">{"".join(out)}</ul>'


def news_list(lang, n=None):
    t = T(lang)
    items = news_items(lang)[:n] if n else news_items(lang)
    lis = ''.join(f'<li class="news-item reveal"><div class="news-meta"><time datetime="{x["date"]}">{E(fmt_date(x["date"], lang))}</time><span class="news-src">{icon("shield", "icon icon-sm")}{E(x["src"])}</span></div>'
                  f'<a href="{E(x["url"])}" rel="noopener" target="_blank">{E(x["t"])}{icon("ext", "icon icon-sm")}<span class="sr-only"> ({E(t["ext"])})</span></a></li>' for x in items)
    return f'<ul class="news-list" data-news-list>{lis}</ul>'


def build_updates(lang):
    path = 'updates/'
    R = depth_prefix(lang, path)
    L = R + lang + '/'
    p, t = P(lang), T(lang)
    crumbs = [(t['home'], ''), (p['upd_h1'], path)]
    body = page_hero(lang, R, crumbs, p['upd_h1'], p['upd_page_lead'], kicker=p['upd_eyebrow'], img=PAGE_HERO_IMG['updates/'])
    ins = rebase(legacy_section(lang, 'insights'), R)
    body += f'''<section class="section"><div class="container"><div class="section-head"><div><h2>{E(p["upd_topics_h"])}</h2></div></div>{feature_cards(lang, R)}</div></section>
<section class="section section--alt"><div class="container narrow-wide"><div class="section-head"><div><h2>{E(p["upd_news_h"])}</h2><p class="lead">{E(p["news_lead"])}</p></div></div>
  {news_list(lang)}<p class="small muted">{E(p["news_auto_note"])}</p></div></section>
{fix_svg_case(ins.replace('<section class="section insights">', '<section class="section insights" id="insights">', 1))}'''
    write_page(lang, path, layout(lang, path, p['upd_title'], p['upd_desc'], body, nav_key='updates', breadcrumbs=crumbs))
    add_search(lang, path, p['upd_h1'], p['upd_page_lead'], t['nav_updates'], ' '.join(n['t'] for n in news_items(lang)))


def build_einvoicing(lang):
    path = 'updates/e-invoicing/'
    R = depth_prefix(lang, path)
    L = R + lang + '/'
    p, t = P(lang), T(lang)
    crumbs = [(t['home'], ''), (p['upd_h1'], 'updates/'), (p['ei_h1'], path)]
    body = page_hero(lang, R, crumbs, p['ei_h1'], p['ei_lead'], kicker=p['ei_kicker'], img='1763038311036-6d18805537e5')
    what = ''.join(f'<p>{E(x)}</p>' for x in p['ei_what'])
    why = ''.join(f'<li class="reveal">{icon(ic)}<h3>{E(a)}</h3><p>{E(b)}</p></li>' for (a, b), ic in zip(p['ei_why'], ('calendar', 'chip', 'gavel', 'chart')))
    phases = []
    for (d_txt, h, txt), iso in zip(p['ei_phases'], ('2026-07-01', '2026-10-30', '2027-01-01', '2027-03-31', '2027-07-01', '2027-10-01')):
        phases.append(f'<li class="ph-item reveal{" is-past" if dt.date.fromisoformat(iso) < TODAY else ""}" data-date="{iso}"><span class="ph-dot" aria-hidden="true"></span><p class="ph-date">{E(d_txt)}</p><h3>{E(h)}</h3><p>{E(txt)}</p></li>')
    helps = ''.join(f'<li>{icon("check")}<span>{E(x)}</span></li>' for x in p['ei_help'])
    srcs = ''.join(f'<li>{src_link(k, lang)}</li>' for k in ('mof_einv', 'mof_einv_244', 'mof_einv_66'))
    body += f'''<section class="section"><div class="container ei-layout">
  <div class="ei-main"><h2>{E(p["ei_what_h"])}</h2>{what}</div>
  <aside class="ei-aside"><div class="next-panel"><h2>{E(p["ei_cta_h"])}</h2><p>{E(p["ei_cta_p"])}</p><div class="btn-row"><a class="btn btn-gold" href="{L}services/einvoicing/">{E(SVC["einvoicing"][lang]["title"])}</a>
    <a class="btn btn-outline" href="https://wa.me/{WHATSAPP}" rel="noopener" target="_blank">{icon("wa")}<span>{E(p["whatsapp_cta"])}</span></a></div></div></aside>
</div></section>
<section class="section section--alt"><div class="container"><h2>{E(p["ei_why_h"])}</h2><ul class="why-cards">{why}</ul></div></section>
<section class="section"><div class="container"><div class="section-head"><div><h2>{E(p["ei_phases_h"])}</h2><p class="lead">{E(p["ei_phases_note"])}</p></div></div>
  <ol class="phases" data-phases>{"".join(phases)}</ol></div></section>
<section class="section section--alt"><div class="container ei-layout"><div class="ei-main"><h2>{E(p["ei_help_h"])}</h2><ul class="includes">{helps}</ul>
  <div class="btn-row"><a class="btn btn-primary" href="{L}services/einvoicing/">{E(SVC["einvoicing"][lang]["title"])}</a><a class="btn btn-outline" href="{L}services/accounting-systems/">{E(SVC["accounting-systems"][lang]["title"])}</a></div></div>
  <aside class="ei-aside"><h2 class="h3">{E(p["ei_sources_h"])}</h2><ul class="src-list">{srcs}</ul><p class="small muted">{E(t["last_reviewed"])}: <time datetime="{REVIEWED}">{E(REVIEWED_TXT[lang])}</time></p></aside></div></section>'''
    body += cta_band(lang, R, 'einvoicing')
    ld = [{'@context': 'https://schema.org', '@type': 'Article', '@id': abs_url(lang, path) + '#article', 'headline': p['ei_h1'], 'description': p['ei_desc'],
           'inLanguage': LANGS[lang]['html'], 'datePublished': REVIEWED, 'dateModified': REVIEWED, 'author': {'@id': f'{SITE_URL}/#organization'},
           'publisher': {'@id': f'{SITE_URL}/#organization'}, 'mainEntityOfPage': abs_url(lang, path),
           'citation': [src_of(k, lang)[0] for k in ('mof_einv', 'mof_einv_244', 'mof_einv_66')]}]
    write_page(lang, path, layout(lang, path, p['ei_title'], p['ei_desc'], body, nav_key='updates', og_type='article', ld=ld, breadcrumbs=crumbs))
    add_search(lang, path, p['ei_h1'], p['ei_lead'], t['nav_updates'], ' '.join(p['ei_what'] + [a for a, _, _ in p['ei_phases']] + [b for _, b, _ in p['ei_phases']]))


# ----------------------------------------------------------------------------- pages: profile
def pdf_name(lang):
    return f'road-one-company-profile-{lang}.pdf'


def profile_content(lang):
    """Return a normalised dict of profile content for any language."""
    if lang in FULL:
        p = P(lang)
        about_how = legacy_soup(lang, 'about/')
        steps = []
        for li in about_how.select('.road-steps .road-step'):
            h = li.find('h3')
            pp = li.find('p')
            if h and pp:
                steps.append((h.get_text(' ', strip=True), pp.get_text(' ', strip=True)))
        return dict(h1=p['pr_h1'], lead=p['pr_lead'], overview_h=p['pr_overview_h'], overview=p['pr_overview'], vision_h=p['pr_vision_h'], vision=p['pr_vision'],
                    mission_h=p['pr_mission_h'], mission=p['pr_mission'], values_h=p['pr_values_h'], values=p['pr_values'],
                    services_h=p['pr_services_h'], groups=[(g[lang]['title'], g[lang]['desc'], [s[lang]['title'] for s in SERVICES if s['group'] == g['key']]) for g in GROUPS],
                    how_h=p['pr_how_h'], how=steps[:4], contact_h=p['pr_contact_h'], title=p['pr_title'], desc=p['pr_desc'])
    I = INTL[lang]
    groups = []
    for gi, g in enumerate(GROUPS):
        titles = [I['services'][SLUGS.index(s['slug'])] for s in SERVICES if s['group'] == g['key']]
        groups.append((I['groups'][gi][0], I['groups'][gi][1], titles))
    return dict(h1=I['pr_h1'], lead='', overview_h=I['overview_h'], overview=I['overview'], vision_h=I['vision_h'], vision=I['vision'], mission_h=I['mission_h'],
                mission=I['mission'], values_h=I['values_h'], values=[(v, '') for v in I['values']], services_h=I['services_h'], groups=groups,
                how_h=I['how_h'], how=I['how'], contact_h=I['contact_h'], title=I['pr_title'], desc=I['pr_desc'])


def build_profile(lang):
    path = 'company-profile/'
    R = depth_prefix(lang, path)
    L = R + lang + '/'
    t = T(lang)
    c = profile_content(lang)
    crumbs = [(t['home'], ''), (c['h1'], path)]
    body = page_hero(lang, R, crumbs, c['h1'], c['lead'] or t['tagline'], kicker=t['brand'], img='1758518730384-be3d205838e8')
    ol = OUT or lang
    if ol in FULL:
        dl = (f'<a class="btn btn-gold" href="{R}assets/docs/{pdf_name(lang)}" download type="application/pdf">{icon("download")}<span>{E(t["download_pdf"])}</span></a>'
              f'<p class="small muted">{E(P(lang)["pr_pdf_note"])}</p>')
    else:  # translated languages: their own (draft) PDF plus the approved ar/en ones; text already in that language
        to = T(ol)
        dl = (f'<div data-no-tr><a class="btn btn-gold" href="{R}assets/docs/{pdf_name(ol)}" download type="application/pdf">{icon("download")}<span>{E(to["download_pdf"])}</span></a>'
              f'<p class="small muted">{E(to["pdf_draft"])}</p>'
              f'<div class="btn-row"><a class="btn btn-outline btn-sm" href="{R}assets/docs/{pdf_name("ar")}" download hreflang="ar" lang="ar">{icon("download")}<span>PDF · العربية</span></a>'
              f'<a class="btn btn-outline btn-sm" href="{R}assets/docs/{pdf_name("en")}" download hreflang="en" lang="en">{icon("download")}<span>PDF · English</span></a></div></div>')
    others = ''.join(f'<li><a href="{R}assets/docs/{pdf_name(l)}" download hreflang="{LANGS[l]["html"]}" lang="{LANGS[l]["html"]}">{E(LANGS[l]["name"])}</a></li>' for l in ORDER if l != ol)
    dl += f'<p class="small pr-other-h">{E(t["lang_label"])} · PDF</p><ul class="pr-other">{others}</ul>'
    vals = ''.join(f'<li class="reveal"><h3>{E(a)}</h3>{f"<p>{E(b)}</p>" if b else ""}</li>' for a, b in c['values'])
    grps = ''.join(f'<li class="reveal"><h3>{E(a)}</h3><p>{E(b)}</p><ul class="dot-list">{"".join(f"<li>{E(x)}</li>" for x in items)}</ul></li>' for a, b, items in c['groups'])
    how = ''.join(f'<li class="road-step reveal"><span class="road-node" aria-hidden="true">{i + 1}</span><h3>{E(a)}</h3><p>{E(b)}</p></li>' for i, (a, b) in enumerate(c['how']))
    body += f'''<section class="section"><div class="container pr-intro">
  <div><p class="eyebrow">{E(c["overview_h"])}</p>{"".join(f"<p class='lead'>{E(x)}</p>" if i == 0 else f"<p>{E(x)}</p>" for i, x in enumerate(c["overview"]))}</div>
  <div class="pr-download">{icon("file")}{dl}</div>
</div></section>
<section class="section section--navy"><div class="container vm-grid">
  <div class="vm reveal"><p class="eyebrow eyebrow--light">{E(c["vision_h"])}</p><p class="vm-t">{E(c["vision"])}</p></div>
  <div class="vm reveal"><p class="eyebrow eyebrow--light">{E(c["mission_h"])}</p><p class="vm-t">{E(c["mission"])}</p></div>
</div></section>
<section class="section"><div class="container"><h2>{E(c["values_h"])}</h2><ul class="values">{vals}</ul></div></section>
<section class="section section--alt"><div class="container"><h2>{E(c["services_h"])}</h2><ul class="pr-groups">{grps}</ul>
  <p><a class="link-arrow" href="{L}services/">{E(t["all_services"])} {dirarrow(lang)}</a></p></div></section>
<section class="section"><div class="container"><h2>{E(c["how_h"])}</h2><ol class="road-steps">{how}</ol></div></section>
<section class="section section--alt"><div class="container"><h2>{E(c["contact_h"])}</h2>{contact_cards(lang)}</div></section>'''
    if lang in FULL:
        body += cta_band(lang, R)
    write_page(lang, path, layout(lang, path, c['title'], c['desc'], body, nav_key='profile', breadcrumbs=crumbs))
    add_search(lang, path, c['h1'], c['desc'], t['nav_profile'], ' '.join(c['overview']))


INTL_PDF_NOTE = {
    'fr': 'Le profil PDF est disponible en arabe et en anglais. Une version française traduite par un professionnel n’est pas encore disponible.',
    'es': 'El perfil en PDF está disponible en árabe e inglés. Aún no hay una versión en español traducida profesionalmente.',
    'de': 'Das PDF-Profil ist auf Arabisch und Englisch verfügbar. Eine professionell übersetzte deutsche Fassung liegt noch nicht vor.',
    'zh': 'PDF 版公司简介提供阿拉伯语和英语版本，经专业翻译的中文版本尚未提供。',
    'ru': 'PDF-профиль доступен на арабском и английском языках. Профессиональный перевод на русский язык пока не готов.',
    'hi': 'PDF प्रोफ़ाइल अरबी और अंग्रेज़ी में उपलब्ध है। पेशेवर रूप से अनूदित हिंदी संस्करण अभी उपलब्ध नहीं है।',
    'ur': 'پی ڈی ایف پروفائل عربی اور انگریزی میں دستیاب ہے۔ پیشہ ورانہ طور پر ترجمہ شدہ اردو ورژن ابھی دستیاب نہیں ہے۔',
}


def contact_cards(lang):
    t = T(lang)
    hours = {'ar': 'الاثنين – السبت، 8:00 صباحاً – 6:00 مساءً', 'en': 'Monday – Saturday, 8:00 am – 6:00 pm'}.get(lang) or INTL[lang]['hours']
    loc = t['footer_location'] if lang in FULL else INTL[lang]['location']
    return f'''<ul class="contact-cards">
  <li>{icon("wa")}<p class="cc-l">WhatsApp</p><a href="https://wa.me/{WHATSAPP}" rel="noopener" target="_blank" dir="ltr">{PHONE}</a></li>
  <li>{icon("phone")}<p class="cc-l">{E(t["phone"])}</p><a href="tel:{PHONE_HREF}" dir="ltr">{PHONE}</a></li>
  <li>{icon("mail")}<p class="cc-l">{E(t["email"])}</p><a href="mailto:{EMAIL}">{EMAIL}</a></li>
  <li>{icon("insta")}<p class="cc-l">Instagram</p><a href="{INSTAGRAM}" rel="noopener" target="_blank"><bdi dir="ltr">{INSTAGRAM_HANDLE}</bdi></a></li>
  <li>{icon("pin")}<p class="cc-l">{E(loc)}</p><p>{icon("clock", "icon icon-sm")}{E(hours)}</p></li>
</ul>'''


# ----------------------------------------------------------------------------- pages: home
def hero(lang, R):
    L = R + lang + '/'
    t, p = T(lang), (P(lang) if lang in FULL else None)
    if lang in FULL:
        s = legacy_soup(lang, '')
        h = s.find('section', class_='hero')
        h1 = h.find('h1').get_text(' ', strip=True)
        lead = h.find('p', class_='lead').get_text(' ', strip=True)
        eyebrow = p['hero_eyebrow']
        b1 = (f'{L}book-consultation/', t['cta_book'])
        b2 = (f'{L}services/', {'ar': 'استكشف خدماتنا', 'en': 'Explore our services'}[lang])
        strip = [li.get_text(' ', strip=True) for li in s.select('.value-strip li')]
        KR = {'ar': ('يوم|ساعة|دقيقة|ثانية', 'الموعد السابق', 'الموعد التالي', 'إيقاف التبديل التلقائي', 'تشغيل التبديل التلقائي', 'الموعد {i} من {n}'),
              'en': ('days|hrs|min|sec', 'Previous deadline', 'Next deadline', 'Pause auto-rotation', 'Play auto-rotation', 'Deadline {i} of {n}')}[lang]
        card = f'''<aside class="hero-card" aria-labelledby="hc-h" data-kd-rotator data-kd-units="{E(KR[0])}" data-kd-prev="{E(KR[1])}" data-kd-next="{E(KR[2])}" data-kd-pause="{E(KR[3])}" data-kd-play="{E(KR[4])}" data-kd-of="{E(KR[5])}"><p class="hc-h" id="hc-h">{icon("calendar")}<span>{E(p["hero_card"])}</span></p>
      {keydates_cards(lang, R, 6)}
      <p class="hc-note">{E(p["hero_card_note"])}</p><a class="link-arrow link-arrow--light" href="{L}key-dates/">{E(p["hero_card_all"])} {dirarrow(lang)}</a></aside>'''
    else:
        I = INTL[lang]
        h1, lead, eyebrow = I['h1'], I['lead'], I['hero_eyebrow']
        b1 = (f'{L}contact/', I['btn_contact'])
        b2 = (f'{L}services/', I['btn_services'])
        strip = []
        card = ''
    strip_html = ''.join(f'<li>{icon("check", "icon icon-sm")}<span>{E(x)}</span></li>' for x in strip)
    return f'''<section class="hero hero--photo">
  <div class="hero-bg" aria-hidden="true">{picture("1661630802951-9bf877543041", "", "hero-img", eager=True, widths=(640, 1024, 1600, 2200))}<span class="hero-shade"></span><span class="hero-grain"></span><svg class="hero-growth" viewBox="0 0 600 320" preserveAspectRatio="xMaxYMax meet" aria-hidden="true" focusable="false"><g class="hg-grid"><path d="M0 300H600M0 240H600M0 180H600M0 120H600M0 60H600"/></g><rect class="hg-bar" x="40" y="244" width="52" height="56" rx="6" style="--i:0"/><rect class="hg-bar" x="132" y="212" width="52" height="88" rx="6" style="--i:1"/><rect class="hg-bar" x="224" y="188" width="52" height="112" rx="6" style="--i:2"/><rect class="hg-bar" x="316" y="150" width="52" height="150" rx="6" style="--i:3"/><rect class="hg-bar" x="408" y="114" width="52" height="186" rx="6" style="--i:4"/><rect class="hg-bar" x="500" y="64" width="52" height="236" rx="6" style="--i:5"/><polyline class="hg-line" pathLength="1" points="66,218 158,186 250,162 342,124 434,88 526,38"/><circle class="hg-dot" cx="526" cy="38" r="7"/></svg></div>
  <div class="container hero-grid{" hero-grid--solo" if not card else ""}">
    <div class="hero-copy"><p class="eyebrow eyebrow--light">{E(eyebrow)}</p><h1>{E(h1)}</h1><p class="lead">{E(lead)}</p>
      <div class="btn-row"><a class="btn btn-gold btn-lg" href="{b1[0]}">{E(b1[1])}</a><a class="btn btn-outline-light btn-lg" href="{b2[0]}">{E(b2[1])}</a>
      <a class="hero-wa" href="https://wa.me/{WHATSAPP}" rel="noopener" target="_blank">{icon("wa")}<span>{E(t["whatsapp"])}</span></a></div>
      {f'<ul class="hero-strip">{strip_html}</ul>' if strip_html else ''}
    </div>
    {card}
  </div>
  <a class="hero-scroll" href="#after-hero" aria-label="{E(t["learn_more"])}"><span></span></a>
</section>'''


def sec_head(eyebrow, h2, lead='', link=None, light=False):
    l = f'<a class="link-arrow{" link-arrow--light" if light else ""}" href="{link[0]}">{E(link[1])} {link[2]}</a>' if link else ''
    return (f'<div class="section-head reveal"><div><p class="eyebrow{" eyebrow--light" if light else ""}">{E(eyebrow)}</p><h2>{E(h2)}</h2>'
            f'{f"<p class={chr(34)}lead{chr(34)}>{E(lead)}</p>" if lead else ""}</div>{l}</div>')


def build_home(lang):
    path = ''
    R = depth_prefix(lang, path)
    L = R + lang + '/'
    t = T(lang)
    if lang in FULL:
        p = P(lang)
        meta = json.loads((LEG / lang / '_home' / 'meta.json').read_text())
        approach = legacy_section(lang, 'approach')
        glance = legacy_section(lang, 'glance')
        process = legacy_section(lang, 'process')
        industries = legacy_section(lang, 'industries')
        insights = legacy_section(lang, 'insights')
        faq = legacy_section(lang, 'faq-section')
        cta = fix_forms(legacy_section(lang, 'cta-band'), lang)
        dig_pts = ''.join(f'<li>{icon("check")}<span>{E(x)}</span></li>' for x in p['dig_points'])
        body = hero(lang, R)
        body += f'<div id="after-hero"></div>{with_bg(approach, "approach")}'
        body += f'''<section class="section svc-home" id="services"><div class="container">
  {sec_head(p["svc_eyebrow"], p["svc_h2"], p["svc_lead"], (f"{L}services/", t["all_services"], dirarrow(lang)))}
  {services_groups(lang, R)}
</div></section>
<section class="section section--alt pk-home"><div class="container">
  {sec_head(PKG_UI[lang]["teaser_eb"], PKG_UI[lang]["teaser_h"], PKG_UI[lang]["teaser_lead"], (f"{L}packages/", PKG_UI[lang]["all"], dirarrow(lang)))}
  {pkg_cards(lang, R)}
</div></section>
<section class="section section--navy taxes-home"><div class="container">
  {sec_head(p["tax_eyebrow"], p["tax_h2"], p["tax_lead"], (f"{L}taxes/", t["all_taxes"], dirarrow(lang)), light=True)}
  <h3 class="tl-title">{E(p["timeline_h"])}</h3>
  {timeline_block(lang, R)}
</div></section>
{glance}
<section class="section has-bg updates-home" style="--bg-sm:url('{img_url(SECTION_BG["updates"], 900)}');--bg-lg:url('{img_url(SECTION_BG["updates"], 1920)}')"><div class="container">
  {sec_head(p["upd_eyebrow"], p["upd_h2"], p["upd_lead"], (f"{L}updates/", p["upd_more"], dirarrow(lang)))}
  {feature_cards(lang, R, 3)}
</div></section>
<section class="section dig-home"><div class="container dig-grid">
  <div class="dig-media reveal">{picture("1551288049-bebda4e38f71", "", "", sizes="(min-width: 900px) 45vw, 100vw", widths=(480, 800, 1200), ratio=.75)}</div>
  <div class="dig-copy reveal"><p class="eyebrow">{E(p["dig_eyebrow"])}</p><h2>{E(p["dig_h2"])}</h2><p class="lead">{E(p["dig_lead"])}</p><ul class="includes">{dig_pts}</ul>
    <div class="btn-row"><a class="btn btn-primary" href="{L}services/accounting-systems/">{E(SVC["accounting-systems"][lang]["title"])}</a><a class="btn btn-outline" href="{L}services/digital-transformation/">{E(SVC["digital-transformation"][lang]["title"])}</a></div></div>
</div></section>
<section class="section section--alt news-home"><div class="container news-grid">
  <div>{sec_head(p["news_eyebrow"], p["news_h2"], p["news_lead"], (f"{L}updates/", t["ticker_all"], dirarrow(lang)))}{news_list(lang, 5)}</div>
  <div class="kd-home">{sec_head(p["kd_eyebrow"], p["kd_h2"], p["kd_lead"], (f"{L}key-dates/", t["nav_keydates"], dirarrow(lang)))}{keydates_cards(lang, R, 4)}</div>
</div></section>
{insights}
{industries}
<section class="section profile-home"><div class="container prof-grid">
  <div class="prof-media reveal">{picture("1758518730384-be3d205838e8", "", "", sizes="(min-width: 900px) 40vw, 100vw", widths=(480, 800, 1200), ratio=.7)}</div>
  <div class="reveal"><p class="eyebrow">{E(p["prof_eyebrow"])}</p><h2>{E(p["prof_h2"])}</h2><p class="lead">{E(p["prof_lead"])}</p>
    <div class="btn-row"><a class="btn btn-primary" href="{L}company-profile/">{E(p["prof_view"])}</a><a class="btn btn-outline" href="{R}assets/docs/{pdf_name(lang)}" download>{icon("download")}<span>{E(t["download_pdf"])}</span></a></div></div>
</div></section>
{process}
{with_bg(faq, "faq")}
{cta}'''
        body = fix_svg_case(tr_legacy_urls(body))
        title, desc = p['home_title'], p['home_desc']
        ld = []
    else:
        I = INTL[lang]
        body = hero(lang, R)
        grp = ''.join(f'<li class="reveal"><span class="svc-ic">{icon(g["icon"])}</span><h3>{E(I["groups"][i][0])}</h3><p>{E(I["groups"][i][1])}</p>'
                      f'<a class="link-arrow" href="{L}services/#g-{g["key"]}">{E(t["learn_more"])} {dirarrow(lang)}</a></li>' for i, g in enumerate(GROUPS))
        body += f'''<div id="after-hero"></div>
<section class="section"><div class="container">{sec_head(t["nav_services"], I["svc_h2"], "", (f"{L}services/", t["all_services"], dirarrow(lang)))}<ul class="intl-groups">{grp}</ul></div></section>
<section class="section section--navy taxes-home"><div class="container">{sec_head(t["nav_taxes"], I["tax_h2"], I["details"], None, light=True)}{timeline_block(lang, R)}</div></section>
<section class="section section--alt has-bg" style="--bg-sm:url('{img_url(SECTION_BG["updates"], 900)}');--bg-lg:url('{img_url(SECTION_BG["updates"], 1920)}')"><div class="container narrow-wide">{sec_head(t["ticker_label"], I["news_h2"])}{news_list(lang, 5)}</div></section>
<section class="section profile-home"><div class="container prof-grid">
  <div class="prof-media reveal">{picture("1758518730384-be3d205838e8", "", "", sizes="(min-width: 900px) 40vw, 100vw", widths=(480, 800, 1200), ratio=.7)}</div>
  <div class="reveal"><p class="eyebrow">{E(t["nav_profile"])}</p><h2>{E(I["prof_h2"])}</h2><p class="lead">{E(I["overview"][0])}</p><a class="btn btn-primary" href="{L}company-profile/">{E(t["nav_profile"])}</a></div>
</div></section>
{intl_cta(lang, R)}'''
        title, desc = I['home_title'], I['home_desc']
        ld = []
    write_page(lang, path, layout(lang, path, title, desc, body, nav_key='home', ld=ld))
    add_search(lang, path, t['nav_home'], desc, t['nav_home'])


def intl_cta(lang, R):
    I = INTL[lang]
    t = T(lang)
    return f'''<section class="section cta-band"><div class="container cta-grid"><div><h2>{E(I["cta_h"])}</h2><p class="lead">{E(I["cta_p"])}</p>
  <div class="btn-row"><a class="btn btn-gold btn-lg" href="{R}{lang}/contact/">{E(I["btn_contact"])}</a><a class="btn btn-outline-light btn-lg" href="https://wa.me/{WHATSAPP}" rel="noopener" target="_blank">{icon("wa")}<span>{E(t["whatsapp"])}</span></a></div></div></div></section>'''


# ----------------------------------------------------------------------------- pages: intl services + contact
# ----------------------------------------------------------------------------- pages: legacy wrappers
def build_legacy(lang, rel):
    path = rel
    meta = json.loads((LEG / lang / (rel.strip('/') or '_home') / 'meta.json').read_text())
    body = legacy_hero_photo(fix_forms(fix_svg_case(tr_legacy_urls(legacy_soup(lang, rel).decode())), lang), rel)
    ld = json.loads(tr_legacy_urls(json.dumps(meta['ld'], ensure_ascii=False)))
    nav = {'about/': 'about', 'contact/': 'contact', 'faq/': 'updates', 'insights/': 'updates', 'industries/': 'about', 'book-consultation/': 'contact'}.get(rel, 'updates' if rel.startswith('insights/') else '')
    write_page(lang, path, layout(lang, path, meta['title'], meta['description'], body, nav_key=nav, og_type=meta.get('og_type', 'website'), ld=ld))
    txt = BeautifulSoup(body, 'html.parser')
    for f in txt.find_all(['form', 'nav', 'script']):
        f.decompose()
    h1 = txt.find('h1')
    kind = T(lang)['nav_insights'] if rel.startswith('insights/') else ''
    add_search(lang, path, h1.get_text(' ', strip=True) if h1 else meta['title'], meta['description'], kind, txt.get_text(' ', strip=True)[:1500])


def build_search_page(lang):
    path = 'search/'
    R = depth_prefix(lang, path)
    p, t = P(lang), T(lang)
    crumbs = [(t['home'], ''), (p['srch_h1'], path)]
    body = page_hero(lang, R, crumbs, p['srch_h1'], '', ic='search')
    chips = ''.join(f'<li><a class="chip" href="?q={E(x)}">{E(x)}</a></li>' for x in t['trending'])
    body += f'''<section class="section"><div class="container narrow-wide">
  <form class="search-page-form" role="search" method="get" data-search-page><label class="sr-only" for="sq">{E(t["search_ph"])}</label>
    <input id="sq" name="q" type="search" placeholder="{E(t["search_ph"])}" data-search-page-input><button class="btn btn-primary" type="submit">{icon("search")}<span>{E(t["search"])}</span></button></form>
  <p class="search-sub">{E(t["search_trending"])}</p><ul class="chips">{chips}</ul>
  <p role="status" aria-live="polite" data-search-page-status></p><ul class="search-results search-results--page" data-search-page-results></ul>
</div></section>'''
    write_page(lang, path, layout(lang, path, p['srch_title'], p['srch_desc'], body, robots='noindex, follow', breadcrumbs=crumbs))


# ----------------------------------------------------------------------------- root files
def build_root():
    langs = json.dumps({l: LANGS[l]['html'] for l in ORDER})
    links = ''.join(f'<li><a href="{l}/" hreflang="{LANGS[l]["html"]}" lang="{LANGS[l]["html"]}">{E(LANGS[l]["name"])}</a></li>' for l in ORDER)
    hl = ''.join(f'<link rel="alternate" hreflang="{LANGS[l]["html"].split("-")[0] if l != "zh" else "zh-Hans"}" href="{SITE_URL}/{l}/">' for l in ORDER)
    (ROOT / 'index.html').write_text(f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>روود ون للإستشارات الضريبية | Road One Tax Consultancy</title>
<meta name="description" content="استشارات ضريبية ومحاسبية للأعمال في دولة الإمارات العربية المتحدة. Tax and accounting advisory for businesses in the UAE.">
<link rel="canonical" href="{SITE_URL}/ar/">
{hl}<link rel="alternate" hreflang="x-default" href="{SITE_URL}/ar/">
<meta name="robots" content="noindex, follow">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<script>(function(){{var L={langs},c=null;try{{c=localStorage.getItem('ro-lang')}}catch(e){{}}
if(!c||!L[c]){{var n=(navigator.languages||[navigator.language||'ar']);for(var i=0;i<n.length&&!c;i++){{var b=String(n[i]).toLowerCase().split('-')[0];if(L[b])c=b}}}}
location.replace((c||'ar')+'/'+location.search+location.hash)}})()</script>
<style>body{{font-family:system-ui,sans-serif;background:#F8F7F4;color:#102C54;display:grid;place-items:center;min-height:100vh;margin:0}}ul{{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:12px;justify-content:center}}a{{color:#102C54}}</style>
</head>
<body><main><h1>روود ون للإستشارات الضريبية · Road One Tax Consultancy</h1><ul>{links}</ul></main></body>
</html>
''')
    # 404 (absolute links: GitHub Pages serves it from any depth)
    base = '/roadone-website/'
    (ROOT / '404.html').write_text(f'''<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>الصفحة غير موجودة | Page not found — Road One</title><meta name="robots" content="noindex">
<link rel="icon" href="{base}assets/img/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{base}assets/css/site.css?v={ASSET_V["css"]}">
</head><body><main id="main" class="section"><div class="container narrow nf">
<a class="brand" href="{base}ar/">{mark()}<span class="brand-text"><span class="brand-name">روود ون للإستشارات الضريبية</span><span class="brand-alt" lang="en">Road One Tax Consultancy</span></span></a>
<h1>{E(PAGES["ar"]["nf_h1"])}</h1><p class="lead">{E(PAGES["ar"]["nf_p"])}</p>
<div class="btn-row"><a class="btn btn-primary" href="{base}ar/">الرئيسية</a><a class="btn btn-outline" href="{base}ar/search/">البحث</a></div>
<div lang="en" dir="ltr" class="nf-en"><h2>{E(PAGES["en"]["nf_h1"])}</h2><p>{E(PAGES["en"]["nf_p"])}</p>
<div class="btn-row"><a class="btn btn-primary" href="{base}en/">Home</a><a class="btn btn-outline" href="{base}en/search/">Search</a></div></div>
</div></main></body></html>
''')
    # sitemap
    groups = {}
    for pg in PAGES_OUT:
        if pg['path'] == 'search/':
            continue
        k = key_for(pg['lang'], pg['path']) or f'{pg["lang"]}:{pg["path"]}'
        groups.setdefault(k, {})[pg['lang']] = pg['path']
    urls = []
    for k, m in groups.items():
        alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{LANGS[l]["html"].split("-")[0] if l != "zh" else "zh-Hans"}" href="{abs_url(l, p)}"/>' for l, p in m.items())
        xd = m.get('ar', m.get('en'))
        alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{abs_url("ar" if "ar" in m else "en", xd)}"/>'
        for l, p in m.items():
            pri = '1.0' if p == '' and l in FULL else ('0.8' if l in FULL else '0.5')
            urls.append(f'<url><loc>{abs_url(l, p)}</loc><lastmod>{REVIEWED}</lastmod><priority>{pri}</priority>{alts}</url>')
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
                                      + '\n'.join(urls) + '\n</urlset>\n')
    (ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /roadone-website/src/\nDisallow: /roadone-website/tools/\n\nSitemap: {SITE_URL}/sitemap.xml\n'
                                     .replace('/roadone-website/src/', '/src/').replace('/roadone-website/tools/', '/tools/'))
    # llms.txt
    lines = [f'# Road One Tax Consultancy (روود ون للإستشارات الضريبية)', '',
             '> Private tax and accounting advisory firm in Abu Dhabi serving businesses in the United Arab Emirates. Not a government entity. '
             'Content is general information reviewed against official UAE sources (Federal Tax Authority, Ministry of Finance).', '',
             f'- Website: {SITE_URL}/ar/ (Arabic, reference) and {SITE_URL}/en/ (English, reference)',
             f'- Other languages (AI-assisted, not professionally reviewed): ' + ', '.join(f'{SITE_URL}/{l}/' for l in INTL_LANGS),
             f'- Contact: {EMAIL}, WhatsApp/phone {PHONE}, Instagram {INSTAGRAM}', f'- Last content review: {REVIEWED}', '', '## Services (English)']
    lines += [f'- [{s["en"]["title"]}]({SITE_URL}/en/services/{s["slug"]}/): {s["en"]["summary"]}' for s in SERVICES]
    lines += ['', '## UAE taxes (English)'] + [f'- [{x["en"]["name"]}]({SITE_URL}/en/taxes/{x["slug"]}/): {x["en"]["tagline"]} Applies from: {x["en"]["start_txt"]}.' for x in TAXES]
    lines += [f'- [Key compliance dates]({SITE_URL}/en/key-dates/)', f'- [E-invoicing in the UAE]({SITE_URL}/en/updates/e-invoicing/)',
              f'- [Company profile]({SITE_URL}/en/company-profile/) · PDF: {SITE_URL}/assets/docs/{pdf_name("en")}', '', '## Arabic']
    lines += [f'- [{s["ar"]["title"]}]({SITE_URL}/ar/services/{s["slug"]}/)' for s in SERVICES]
    lines += [f'- [{x["ar"]["name"]}]({SITE_URL}/ar/taxes/{x["slug"]}/)' for x in TAXES]
    (ROOT / 'llms.txt').write_text('\n'.join(lines) + '\n')


def build_assets():
    base = (SRC_DIR / 'css' / 'base.css').read_text()
    # Route text colours and surfaces through theme tokens so every palette (incl. dark) works.
    base = re.sub(r'(?<![-\w])color: var\(--navy\)', 'color: var(--ink)', base)
    base = re.sub(r'background(-color)?: var\(--white\)', r'background\1: var(--surface)', base)
    base = base.replace('background: rgb(248 247 244 / .94)', 'background: var(--header-bg)')
    css = base + '\n' + (SRC_DIR / 'css' / 'premium.css').read_text() + '\n' + (SRC_DIR / 'css' / 'experience.css').read_text()
    js = (SRC_DIR / 'js' / 'site.js').read_text()
    (ROOT / 'assets' / 'css' / 'site.css').write_text(css)
    (ROOT / 'assets' / 'js' / 'site.js').write_text(js)
    ASSET_V['css'] = hashlib.md5(css.encode()).hexdigest()[:8]
    ASSET_V['js'] = hashlib.md5(js.encode()).hexdigest()[:8]


def write_data():
    d = ROOT / 'assets' / 'data'
    d.mkdir(parents=True, exist_ok=True)
    for l in ORDER:
        (d / f'search-{l}.json').write_text(json.dumps(SEARCH[l], ensure_ascii=False, separators=(',', ':')))
    auto = d / 'news-auto.json'
    if not auto.exists():
        auto.write_text(json.dumps({'updated': None, 'items': []}))


def intl_seed(lang):
    """Hand-made translations already in the project, so the translated pages keep their wording."""
    I = INTL[lang]
    pairs = [(SVC[s]['en']['title'], I['services'][i]) for i, s in enumerate(SLUGS)]
    pairs += [(g['en']['title'], I['groups'][i][0]) for i, g in enumerate(GROUPS)] + [(g['en']['desc'], I['groups'][i][1]) for i, g in enumerate(GROUPS)]
    pairs += [(UI['en'][k], UI[lang][k]) for k in UI['en'] if k in UI[lang]]
    TR.seed(lang, [UI, LIB_UI, LIB_KINDS, LIB_GROUPS, PKG_UI], pairs)


def build_lang(lang):
    """Every page of the site, from the content of lang ('ar' or 'en'). With OUT set, the English pages are translated into OUT."""
    if True:
        build_home(lang)
        build_services_hub(lang)
        for s in SERVICES:
            (build_legacy_service if s['legacy'] else build_new_service)(lang, s)
        build_taxes_hub(lang)
        for i, x in enumerate(TAXES):
            build_tax(lang, x, i)
        build_keydates(lang)
        build_library(lang)
        build_packages(lang)
        build_updates(lang)
        build_einvoicing(lang)
        build_profile(lang)
        build_search_page(lang)
        for rel in legacy_paths(lang):
            if rel in ('', 'services/') or rel.startswith('services/'):
                continue
            build_legacy(lang, rel)


def main():
    global OUT
    build_assets()
    for lang in FULL:
        build_lang(lang)
    for lang in INTL_LANGS:
        intl_seed(lang)
        OUT = lang
        try:
            build_lang('en')
        finally:
            OUT = None
    missing = sum(len(v) for v in TR.MISSING.values())
    if missing and '--translate' in sys.argv:
        print(f'machine-translating {missing} new strings…')
        TR.fetch_missing()
        os.execv(sys.executable, [sys.executable, __file__])  # build again with the new translations
    write_data()
    build_root()
    print(f'built {len(PAGES_OUT)} pages')
    if missing:
        print(f'WARNING: {missing} strings have no translation yet and show in English; run python3 tools/build.py --translate')


if __name__ == '__main__':
    main()
