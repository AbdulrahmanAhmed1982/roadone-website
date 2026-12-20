"""Translate the English pages into the other site languages (fr, es, de, zh, ru, hi, ur).

Owner rule (20 Dec 2026): every page, section and design that exists in Arabic/English must exist in every
language, and anything added later must reach every language too. So the build renders each page from the
English content and passes it through this module, which swaps every piece of visible text (and the text in
alt / title / aria-label / placeholder attributes, <title>, meta descriptions and JSON-LD) for its translation.

Translations live in tools/translations/<lang>.json (English HTML fragment -> translated fragment).
- Strings that the project already translated by hand (UI labels, legislative library, service names…) are
  seeded from the content modules, so menus and headings keep their existing wording.
- Anything missing is machine-translated by `python3 tools/build.py --translate` (Google Translate web
  endpoint, no key) and stored in the JSON file, so builds are repeatable offline. Without --translate a
  missing string stays in English and the build prints how many are missing.
These languages are AI drafts: every page shows the notice that links to the reviewed ar/en versions.
To correct a translation, edit the value in the JSON file (keep the key) and rebuild.
"""
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bs4 import BeautifulSoup, Comment, NavigableString, Tag

DIR = Path(__file__).resolve().parent / 'translations'
GOOGLE_LANG = {'fr': 'fr', 'es': 'es', 'de': 'de', 'zh': 'zh-CN', 'ru': 'ru', 'hi': 'hi', 'ur': 'ur'}

INLINE = {'a', 'abbr', 'b', 'bdi', 'bdo', 'br', 'cite', 'em', 'i', 'kbd', 'mark', 'q', 's', 'small', 'span', 'strong', 'sub', 'sup', 'time', 'u', 'wbr'}
SKIP = {'script', 'style', 'svg', 'textarea', 'template', 'code', 'pre', 'noscript'}
ATTRS = ('alt', 'title', 'aria-label', 'placeholder', 'data-kd-play', 'data-kd-pause', 'data-kd-prev', 'data-kd-next', 'data-l-pause', 'data-l-play', 'data-kd-of', 'data-label', 'data-search-term', 'label')
LATIN = re.compile(r'[A-Za-z]{2}')
PROTECT = re.compile(r'Road One Tax Consultancy|Road One|EmaraTax|WhatsApp|Instagram|LinkedIn|\{[a-z]+\}')

_cache = {}      # lang -> {key: value}
_seed = {}       # lang -> {key: value} (hand translations from the content modules; win over the cache)
MISSING = {}     # lang -> set(keys)
_dirty = set()


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def cache(lang):
    if lang not in _cache:
        f = DIR / f'{lang}.json'
        _cache[lang] = json.loads(f.read_text()) if f.exists() else {}
    return _cache[lang]


def save():
    DIR.mkdir(exist_ok=True)
    for lang in _dirty:
        (DIR / f'{lang}.json').write_text(json.dumps(dict(sorted(_cache[lang].items())), ensure_ascii=False, indent=0) + '\n')
    _dirty.clear()


# ----------------------------------------------------------------------------- seeding from hand translations
def _pair(en, other, lang, out):
    if isinstance(en, str) and isinstance(other, str):
        if LATIN.search(en) and en.strip() and other.strip() and en != other:
            out.setdefault(norm(html.escape(en, quote=False)), html.escape(other, quote=False))
    elif isinstance(en, dict) and isinstance(other, dict):
        for k in en:
            if k in other:
                _pair(en[k], other[k], lang, out)
    elif isinstance(en, (list, tuple)) and isinstance(other, (list, tuple)) and len(en) == len(other):
        for a, b in zip(en, other):
            _pair(a, b, lang, out)


def _walk(obj, lang, out, depth=0):
    if depth > 8:
        return
    if isinstance(obj, dict):
        if 'en' in obj and lang in obj:
            _pair(obj['en'], obj[lang], lang, out)
        for v in obj.values():
            _walk(v, lang, out, depth + 1)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _walk(v, lang, out, depth + 1)


def seed(lang, objects, pairs=()):
    """objects: content structures keyed by language code; pairs: extra (english, translated) tuples."""
    out = {}
    for o in objects:
        _walk(o, lang, out)
    for en, tr in pairs:
        _pair(en, tr, lang, out)
    _seed[lang] = out


WRAP = re.compile(r'^((?:<[a-z][^<>]*>)*)([^<>]+)((?:</[a-z]+>)*)$')


def lookup(key, lang):
    sd = _seed.get(lang, {})
    if key in sd:
        return sd[key]
    m = WRAP.match(key)  # a hand-translated label wrapped in a link or <strong>: keep the hand translation
    if m and m.group(1) and m.group(2).strip() in sd:
        return m.group(1) + sd[m.group(2).strip()] + m.group(3)
    c = cache(lang)
    if key in c:
        return c[key]
    MISSING.setdefault(lang, set()).add(key)
    return None


# ----------------------------------------------------------------------------- translating HTML
def _has_text(s):
    return bool(LATIN.search(s))


def _is_unit(el):
    for d in el.descendants:
        if isinstance(d, Tag):
            if d.name not in INLINE or d.get('translate') == 'no' or d.has_attr('lang'):
                return False
    return _has_text(el.get_text())


TAG_ATTRS = re.compile(r'<([a-zA-Z][a-zA-Z0-9-]*)(\s[^<>]*?)(/?)>')


def _tr_fragment(inner, lang):
    """inner: an HTML fragment (text and inline tags). Returns the translation or None.
    Tag attributes (links, classes, labels) are replaced by numbered placeholders in the key, so the same
    sentence shares one translation wherever it appears, and are put back after translation."""
    lead = inner[:len(inner) - len(inner.lstrip())]
    trail = inner[len(inner.rstrip()):]
    held = []

    def hold(m):
        held.append(m.group(2))
        return f'<{m.group(1)} i="{len(held) - 1}"{m.group(3)}>'
    key = norm(TAG_ATTRS.sub(hold, inner))
    if not key or not _has_text(re.sub(r'<[^>]+>', '', key)):
        return None
    v = lookup(key, lang)
    if v is None:
        return None
    v = re.sub(r'<([a-zA-Z][a-zA-Z0-9-]*) i="(\d+)"(/?)>', lambda m: f'<{m.group(1)}{held[int(m.group(2))]}{m.group(3)}>' if int(m.group(2)) < len(held) else f'<{m.group(1)}>', v)
    # <bdi> holds identifiers (Instagram handle, phone, email): never translated, so restore it verbatim
    # (machine translation once turned @roadone.tax into "@roadone.taxe").
    orig = re.findall(r'(<bdi\b[^>]*>)(.*?)</bdi>', inner, re.S)
    if orig:
        it = iter(orig)

        def keep(m):
            o = next(it, None)
            return m.group(0) if o is None else o[0] + o[1] + '</bdi>'
        v = re.sub(r'<bdi\b[^>]*>.*?</bdi>', keep, v, flags=re.S)
    return lead + v + trail


def _tr_attrs(soup, lang):
    for el in soup.find_all(True):
        if el.get('translate') == 'no' or el.has_attr('data-no-tr'):
            continue
        u = el.get('data-kd-units')
        if isinstance(u, str) and _has_text(u):
            el['data-kd-units'] = '|'.join(text_or_en(x, lang) for x in u.split('|'))
        for a in ATTRS:
            v = el.get(a)
            if isinstance(v, str) and _has_text(v):
                t = text(v, lang)
                if t is not None:
                    el[a] = t


def _walk_el(el, lang):
    for child in list(el.children):
        if isinstance(child, Comment):
            continue
        if isinstance(child, NavigableString):
            s = str(child)
            if _has_text(s):
                t = _tr_fragment(html.escape(s, quote=False), lang)
                if t is not None:
                    child.replace_with(BeautifulSoup(t, 'html.parser'))
            continue
        if not isinstance(child, Tag) or child.name in SKIP or child.name == 'bdi' or child.get('translate') == 'no' or child.has_attr('lang') or child.has_attr('data-no-tr'):
            continue
        if _is_unit(child):
            inner = child.decode_contents()
            t = _tr_fragment(inner, lang)
            if t is not None:
                child.clear()
                child.append(BeautifulSoup(t, 'html.parser'))
        else:
            _walk_el(child, lang)


def fragment(markup, lang):
    """Translate an HTML fragment (the page body)."""
    soup = BeautifulSoup(markup, 'html.parser')
    _tr_attrs(soup, lang)
    _walk_el(soup, lang)
    return str(soup)


def text(s, lang):
    """Translate a plain-text string (title, description, attribute, JSON-LD value). Returns None if missing."""
    if not isinstance(s, str) or not _has_text(s):
        return s
    t = _tr_fragment(html.escape(s, quote=False), lang)
    return None if t is None else html.unescape(re.sub(r'<[^>]+>', '', t))


def text_or_en(s, lang):
    t = text(s, lang)
    return s if t is None else t


# ----------------------------------------------------------------------------- machine translation of missing strings
def _protect(frag):
    parts = re.split(r'(<[^>]+>)', frag)
    for i, p in enumerate(parts):
        if not p.startswith('<'):
            parts[i] = PROTECT.sub(lambda m: f'<span translate="no">{m.group(0)}</span>', p)
    return ''.join(parts)


def _unprotect(frag):
    return re.sub(r'<span translate="no">(.*?)</span>', r'\1', frag)


def _clean(s, lang):
    s = _unprotect(s)
    s = re.sub(r'(</(?:a|strong|b|em|span|bdi)>) ([.,:;)])', r'\1\2', s) if lang != 'fr' else re.sub(r'(</(?:a|strong|b|em|span|bdi)>) ([.,)])', r'\1\2', s)
    s = re.sub(r'([(]) (<)', r'\1\2', s)
    return s.strip()


def _google(batch, lang):
    data = urllib.parse.urlencode([('q', _protect(k)) for k in batch]).encode()
    url = f'https://translate.googleapis.com/translate_a/t?client=gtx&sl=en&tl={GOOGLE_LANG[lang]}&format=html'
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/x-www-form-urlencoded;charset=utf-8', 'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=60) as r:
                res = json.loads(r.read().decode())
            if len(batch) == 1 and isinstance(res, str):
                res = [res]
            res = [x[0] if isinstance(x, list) else x for x in res]
            if len(res) != len(batch):
                raise ValueError('length mismatch')
            return [_clean(x, lang) for x in res]
        except Exception as e:  # rate limit or network hiccup: back off and retry
            err = e
            time.sleep(2 * (attempt + 1) ** 2)
    raise RuntimeError(f'translation failed for {lang}: {err}')


def fetch_missing(limit_chars=3500, workers=3):
    """Machine-translate every missing string, store them in the cache and save. Returns the count."""
    total = 0
    for lang, keys in MISSING.items():
        keys = sorted(k for k in keys if k not in cache(lang))
        batches, cur, size = [], [], 0
        for k in keys:
            if cur and (size + len(k) > limit_chars or len(cur) >= 60):
                batches.append(cur); cur, size = [], 0
            cur.append(k); size += len(k)
        if cur:
            batches.append(cur)
        print(f'  {lang}: {len(keys)} strings in {len(batches)} requests', file=sys.stderr)

        def run(b):
            return b, _google(b, lang)
        with ThreadPoolExecutor(workers) as ex:
            for b, res in ex.map(run, batches):
                for k, v in zip(b, res):
                    cache(lang)[k] = v
        _dirty.add(lang)
        total += len(keys)
        save()
    MISSING.clear()
    return total
