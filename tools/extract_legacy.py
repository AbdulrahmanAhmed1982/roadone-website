"""One-time: extract the <main> content and page metadata of the original static pages
into src/legacy/ so the new templates can wrap them without losing any wording."""
import json, re, sys
from pathlib import Path
from bs4 import BeautifulSoup
ROOT = Path(__file__).resolve().parent.parent
out = ROOT / 'src' / 'legacy'
for lang in ('ar', 'en'):
    for f in sorted((ROOT / lang).rglob('index.html')):
        rel = f.parent.relative_to(ROOT / lang).as_posix()
        rel = '' if rel == '.' else rel
        html = f.read_text(encoding='utf-8')
        s = BeautifulSoup(html, 'lxml')
        main = s.find('main')
        inner = ''.join(str(c) for c in main.contents)
        ld = []
        for sc in s.find_all('script', type='application/ld+json'):
            d = json.loads(sc.string)
            t = d.get('@type')
            t = t if isinstance(t, list) else [t]
            if set(t) & {'Organization', 'WebSite', 'ProfessionalService', 'WebPage'}:
                if 'WebPage' in t and d.get('dateModified'):
                    pass
                continue
            ld.append(d)
        meta = {
            'title': s.title.string,
            'description': s.find('meta', attrs={'name': 'description'})['content'],
            'og_type': (s.find('meta', property='og:type') or {}).get('content', 'website'),
            'ld': ld,
        }
        d = out / lang / (rel or '_home')
        d.mkdir(parents=True, exist_ok=True)
        (d / 'main.html').write_text(inner, encoding='utf-8')
        (d / 'meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
        print(lang, rel or '/', len(inner), [x.get('@type') for x in ld])
