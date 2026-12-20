#!/usr/bin/env python3
"""Static checks for the built site: links, anchors, ids, metadata, JSON-LD, hreflang."""
import json
import sys
from pathlib import Path
from urllib.parse import urlparse, unquote

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://abdulrahmanahmed1982.github.io/roadone-website'
LANGS = ['ar', 'en', 'fr', 'es', 'de', 'zh', 'ru', 'hi', 'ur']
pages = sorted(p for l in LANGS for p in (ROOT / l).rglob('index.html'))
errors, warns = [], []
ids_cache = {}
hreflang = {}


def ids_of(path):
    if path not in ids_cache:
        s = BeautifulSoup(path.read_text(), 'lxml')
        ids_cache[path] = {e['id'] for e in s.find_all(id=True)}
    return ids_cache[path]


for p in pages:
    rel = p.relative_to(ROOT)
    s = BeautifulSoup(p.read_text(), 'lxml')
    t = s.title.string if s.title else ''
    if not t: errors.append(f'{rel}: no title')
    d = s.find('meta', attrs={'name': 'description'})
    if not d or len(d['content']) < (20 if rel.parts[0] == 'zh' else 50): warns.append(f'{rel}: short/missing description')
    if len(s.find_all('h1')) != 1: errors.append(f'{rel}: h1 count {len(s.find_all("h1"))}')
    can = s.find('link', rel='canonical')
    if not can: errors.append(f'{rel}: no canonical')
    ids = [e['id'] for e in s.find_all(id=True)]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup: errors.append(f'{rel}: duplicate ids {sorted(dup)[:5]}')
    for sc in s.find_all('script', type='application/ld+json'):
        try: json.loads(sc.string)
        except Exception as e: errors.append(f'{rel}: bad JSON-LD {e}')
    for img in s.find_all('img'):
        if not img.has_attr('alt'): errors.append(f'{rel}: img without alt')
    alts = {a['hreflang']: a['href'] for a in s.find_all('link', rel='alternate') if a.has_attr('hreflang')}
    hreflang[can['href'] if can else str(rel)] = alts
    for a in s.find_all(['a', 'link', 'script', 'img', 'source', 'form']):
        url = a.get('href') or a.get('src') or a.get('action')
        if not url or url.startswith(('mailto:', 'tel:', 'javascript:', 'data:')): continue
        if url.startswith('http'):
            if url.startswith(SITE):
                tp = ROOT / unquote(urlparse(url).path[len('/roadone-website/'):])
                if a.name == 'link' and a.get('rel') and a['rel'][0] in ('canonical', 'alternate'):
                    if not (tp / 'index.html').exists() and not tp.exists(): errors.append(f'{rel}: abs link missing {url}')
            continue
        u = urlparse(url)
        if not u.path:
            if u.fragment and u.fragment not in ids_of(p) and u.fragment != 'main': errors.append(f'{rel}: missing anchor #{u.fragment}')
            continue
        target = (p.parent / unquote(u.path)).resolve()
        if target.is_dir(): target = target / 'index.html'
        if not target.exists(): errors.append(f'{rel}: broken {url}'); continue
        if u.fragment and target.suffix == '.html' and u.fragment not in ids_of(target): errors.append(f'{rel}: missing anchor {url}')

# hreflang reciprocity
for can, alts in hreflang.items():
    for code, href in alts.items():
        if code == 'x-default': continue
        back = hreflang.get(href)
        if back is None: errors.append(f'hreflang target not a page: {href} (from {can})')
        elif can not in back.values(): errors.append(f'hreflang not reciprocal: {can} -> {href}')

print(f'{len(pages)} pages checked; {len(errors)} errors; {len(warns)} warnings')
for e in errors[:60]: print('ERR', e)
for w in warns[:20]: print('WARN', w)
sys.exit(1 if errors else 0)
