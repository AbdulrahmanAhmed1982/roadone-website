#!/usr/bin/env python3
"""Refresh assets/data/news-auto.json from official Ministry of Finance RSS feeds.

Only headlines, links and dates are stored (no article text), and only items that
mention tax topics. If a feed cannot be reached the existing file is left unchanged,
so the site keeps showing the manually reviewed list built into each page.
Run by .github/workflows/news.yml (GitHub Actions, free for public repositories).
"""
import datetime as dt
import email.utils
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'data' / 'news-auto.json'
FEEDS = [('en', 'https://mof.gov.ae/en/feed/', 'Ministry of Finance'), ('ar', 'https://mof.gov.ae/ar/feed/', 'وزارة المالية')]
KEYWORDS = re.compile(r'tax|vat|excise|e-?invoic|pillar|top-?up|ضريب|الفوترة|الانتقائية|القيمة المضافة', re.I)
MONTHS = {'ar': ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'],
          'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']}


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; RoadOneNewsBot/1.0)', 'Accept': 'application/rss+xml, application/xml'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def main():
    items, ok = [], 0
    for lang, url, source in FEEDS:
        try:
            root = ET.fromstring(fetch(url))
            ok += 1
        except Exception as e:  # network, WAF or parse error: keep going
            print(f'skip {url}: {e}', file=sys.stderr)
            continue
        for it in root.iter('item'):
            title = (it.findtext('title') or '').strip()
            link = (it.findtext('link') or '').strip()
            if not title or not link.startswith('https://mof.gov.ae/') or not KEYWORDS.search(title):
                continue
            try:
                d = email.utils.parsedate_to_datetime(it.findtext('pubDate')).date()
            except Exception:
                continue
            items.append(dict(lang=lang, title=title[:220], url=link, date=d.isoformat(), date_txt=f'{d.day} {MONTHS[lang][d.month - 1]} {d.year}', source=source))
    if not ok:
        print('no feed reachable; leaving file unchanged')
        return
    items.sort(key=lambda x: x['date'], reverse=True)
    data = {'updated': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), 'items': items[:30]}
    old = json.loads(OUT.read_text()) if OUT.exists() else {}
    if old.get('items') == data['items']:
        print('no change')
        return
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    print(f'wrote {len(data["items"])} items')


if __name__ == '__main__':
    main()
