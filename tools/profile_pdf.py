#!/usr/bin/env python3
"""Company profile PDFs in every site language, in Road One's unified design.

    python3 tools/profile_pdf.py && node tools/pdf.js

Writes print HTML to build/pdf/ and the PDFs to assets/docs/. Arabic and English are the
approved versions; the other languages are machine-translated drafts and say so on the cover.
CJK, Devanagari and Cyrillic need the Noto fonts in build/fonts/ (see tools/README.md).
"""
import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B  # noqa: E402

E = html.escape
OUT = B.ROOT / 'build' / 'pdf'
OUT.mkdir(parents=True, exist_ok=True)
FONTS = (B.ROOT / 'assets' / 'fonts').as_uri()

L = {
    'ar': dict(doc='الملف التعريفي', year='2026', taxes='الضرائب التي نغطيها', applies='بدء التطبيق', contact='تواصل معنا', web='الموقع الإلكتروني',
               note='معلومات عامة حتى ديسمبر 2026.', svc='خدماتنا'),
    'en': dict(doc='Company Profile', year='2026', taxes='Taxes we cover', applies='Applies from', contact='Contact us', web='Website',
               note='General information as at December 2026.', svc='Our services'),
    'fr': dict(doc='Profil de l’entreprise', year='2026', taxes='Les impôts que nous couvrons', applies='En vigueur depuis', contact='Nous contacter', web='Site web',
               note='Informations générales à décembre 2026.', svc='Nos services'),
    'es': dict(doc='Perfil corporativo', year='2026', taxes='Impuestos que cubrimos', applies='Vigente desde', contact='Contáctenos', web='Sitio web',
               note='Información general a diciembre de 2026.', svc='Nuestros servicios'),
    'de': dict(doc='Unternehmensprofil', year='2026', taxes='Steuern, die wir abdecken', applies='Gilt seit', contact='Kontakt', web='Website',
               note='Allgemeine Informationen, Stand Dezember 2026.', svc='Unsere Leistungen'),
    'zh': dict(doc='公司简介', year='2026', taxes='我们涵盖的税种', applies='实施日期', contact='联系我们', web='网站',
               note='截至 2026 年 12 月的一般信息。', svc='我们的服务'),
    'ru': dict(doc='Профиль компании', year='2026', taxes='Налоги, с которыми мы работаем', applies='Действует с', contact='Связаться с нами', web='Сайт',
               note='Общая информация по состоянию на декабрь 2026 года.', svc='Наши услуги'),
    'hi': dict(doc='कंपनी प्रोफ़ाइल', year='2026', taxes='जिन करों में हम सहायता करते हैं', applies='लागू होने की तिथि', contact='संपर्क करें', web='वेबसाइट',
               note='दिसंबर 2026 तक की सामान्य जानकारी।', svc='हमारी सेवाएँ'),
    'ur': dict(doc='کمپنی پروفائل', year='2026', taxes='ٹیکس جن میں ہم مدد کرتے ہیں', applies='نفاذ کی تاریخ', contact='ہم سے رابطہ کریں', web='ویب سائٹ',
               note='دسمبر 2026 تک کی عمومی معلومات۔', svc='ہماری خدمات'),
}
HOURS = {'ar': 'الاثنين – السبت، 8:00 صباحاً – 6:00 مساءً', 'en': 'Monday – Saturday, 8:00 am – 6:00 pm', 'fr': 'Du lundi au samedi, 8 h – 18 h',
         'es': 'De lunes a sábado, 8:00 – 18:00', 'de': 'Montag bis Samstag, 8:00 – 18:00 Uhr', 'zh': '周一至周六 8:00 – 18:00', 'ru': 'Понедельник – суббота, 8:00 – 18:00',
         'hi': 'सोमवार – शनिवार, सुबह 8:00 – शाम 6:00', 'ur': 'پیر – ہفتہ، صبح 8:00 – شام 6:00'}
NOTO = (B.ROOT / 'build' / 'fonts').as_uri()
EXTRA_FONTS = {'zh': ['noto-sans-sc/400.css', 'noto-sans-sc/700.css'], 'hi': ['noto-sans-devanagari/400.css', 'noto-sans-devanagari/700.css'],
               'ru': ['noto-sans/400.css', 'noto-sans/600.css', 'noto-sans/700.css'], 'ur': ['noto-naskh-arabic/400.css', 'noto-naskh-arabic/700.css']}
FAMILY = {'zh': "Plex,'Noto Sans SC',sans-serif", 'hi': "Plex,'Noto Sans Devanagari',sans-serif", 'ru': "Plex,'Noto Sans',sans-serif", 'ur': "Plex,'Noto Naskh Arabic',sans-serif"}


def page(lang):
    t, l = B.T(lang), L[lang]
    c = B.profile_content(lang)
    d = B.LANGS[lang]['dir']
    vals = ''.join(f'<li><h4>{E(a)}</h4><p>{E(b)}</p></li>' for a, b in c['values'])
    gh = []
    full = lang in B.FULL
    for gi, g in enumerate(B.GROUPS):
        if full:
            items = ''.join(f'<li><strong>{E(s[lang]["title"])}</strong><span>{E(s[lang]["summary"])}</span></li>' for s in B.SERVICES if s['group'] == g['key'])
            gt, gd = g[lang]['title'], g[lang]['desc']
        else:
            gt, gd, titles = c['groups'][gi]
            items = ''.join(f'<li><strong>{E(x)}</strong></li>' for x in titles)
        gh.append(f'<section class="grp"><h3>{E(gt)}</h3><p class="gd">{E(gd)}</p><ul class="svc">{items}</ul></section>')
    hd = f'<div class="hd"><strong>{E(t["brand"])}</strong><span>{E(l["doc"])}</span></div>'
    how = ''.join(f'<li><span class="n">{i + 1}</span><div><h4>{E(a)}</h4><p>{E(b)}</p></div></li>' for i, (a, b) in enumerate(c['how']))
    tx_rows = [(x[lang]['name'], x[lang]['start_txt']) if full else tuple(B.INTL[lang]['taxes'][i]) for i, x in enumerate(B.TAXES)]
    taxes = ''.join(f'<li><span class="yr">{x["start"][:4]}</span><div><h4>{E(n)}</h4><p>{E(l["applies"])}: {E(st)}</p></div></li>' for x, (n, st) in zip(B.TAXES, tx_rows))
    imports = ''.join(f'@import url({NOTO}/{f});' for f in EXTRA_FONTS.get(lang, []))
    family = FAMILY.get(lang, 'Plex,sans-serif')
    rtl = d == 'rtl'
    draft = '' if B.LANGS[lang]['reviewed'] else f'<p class="draft">{E(t["pdf_draft"])}</p>'
    return f'''<!DOCTYPE html><html lang="{B.LANGS[lang]["html"]}" dir="{d}"><head><meta charset="utf-8"><title>{E(t["brand"])} — {E(l["doc"])}</title>
<style>
{imports}
@font-face{{font-family:Plex;font-weight:400;src:url({FONTS}/plex-arabic-400.woff2) format("woff2");unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFC}}
@font-face{{font-family:Plex;font-weight:600;src:url({FONTS}/plex-arabic-600.woff2) format("woff2");unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFC}}
@font-face{{font-family:Plex;font-weight:700;src:url({FONTS}/plex-arabic-700.woff2) format("woff2");unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFC}}
@font-face{{font-family:Plex;font-weight:400;src:url({FONTS}/plex-latin-400.woff2) format("woff2");unicode-range:U+0000-00FF,U+2000-206F}}
@font-face{{font-family:Plex;font-weight:600;src:url({FONTS}/plex-latin-600.woff2) format("woff2");unicode-range:U+0000-00FF,U+2000-206F}}
@font-face{{font-family:Plex;font-weight:700;src:url({FONTS}/plex-latin-700.woff2) format("woff2");unicode-range:U+0000-00FF,U+2000-206F}}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box}} body{{margin:0;font-family:{family};color:#172338;font-size:10.5pt;line-height:{1.85 if rtl else 1.6}}}
h1,h2,h3,h4{{color:#102C54;margin:0 0 6pt;line-height:1.3}} p{{margin:0 0 8pt}} ul,ol{{list-style:none;margin:0;padding:0}}
.pg{{width:210mm;height:297mm;padding:22mm 20mm 20mm;position:relative;page-break-after:always;overflow:hidden;background:#F8F7F4}}
.pg:last-child{{page-break-after:auto}}
.cover{{background:linear-gradient(160deg,#102C54 0%,#0C2344 70%,#06122A 100%);color:#DCE3EE;padding:26mm 22mm}}
.cover .mark{{width:30mm;height:auto;color:#fff}} .cover h1{{color:#fff;font-size:30pt;margin-top:58mm;font-weight:700}}
.cover .alt{{color:#DCC79A;font-size:13pt;font-weight:600;margin-bottom:10mm}} .cover .doc{{display:inline-block;border:1px solid #C5A466;color:#DCC79A;padding:4pt 12pt;border-radius:30pt;font-weight:600;font-size:11pt}}
.cover .tag{{font-size:15pt;color:#fff;max-width:140mm;margin-top:10mm}} .cover .foot{{position:absolute;bottom:22mm;inset-inline:22mm;display:flex;justify-content:space-between;border-top:1px solid rgba(255,255,255,.2);padding-top:6mm;font-size:9.5pt;color:#B9C3D3}}
.cover .road{{position:absolute;inset-inline-end:-30mm;top:40mm;width:150mm;height:220mm;border-inline-start:2px dashed rgba(197,164,102,.45);border-radius:0 0 0 160mm;transform:rotate(8deg)}}
.hd{{display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #C5A466;padding-bottom:4mm;margin-bottom:9mm;font-size:9pt;color:#5F687A}}
.hd strong{{color:#102C54}} .eb{{color:#7D5F28;font-weight:700;font-size:9.5pt;letter-spacing:{0 if rtl or lang in ("zh", "hi") else ".08em"};text-transform:{"none" if rtl else "uppercase"};margin-bottom:3mm}}
h2{{font-size:20pt;margin-bottom:5mm}} .lead{{font-size:12.5pt;color:#102C54}}
.vm{{display:grid;grid-template-columns:1fr 1fr;gap:6mm;margin:10mm 0 12mm}} .vm div{{background:#102C54;color:#DCE3EE;border-radius:4mm;padding:7mm}} .vm h3{{color:#DCC79A;font-size:11pt}} .vm p{{color:#fff;font-size:12pt;margin:0}}
.vals{{display:grid;grid-template-columns:repeat(5,1fr);gap:3mm}} .vals li{{background:#fff;border:1px solid #E3DDD0;border-top:3px solid #C5A466;border-radius:3mm;padding:4mm}} .vals h4{{font-size:10.5pt}} .vals p{{font-size:8.5pt;color:#475266;margin:0}}
.grp{{margin-bottom:6mm}} .grp h3{{font-size:13pt;border-inline-start:3px solid #C5A466;padding-inline-start:3mm}} .gd{{color:#475266;font-size:9.5pt}}
.svc{{display:grid;grid-template-columns:1fr 1fr;gap:2.5mm}} .svc li{{background:#fff;border:1px solid #E3DDD0;border-radius:2.5mm;padding:3mm 4mm;display:grid;gap:1mm}} .svc strong{{color:#102C54;font-size:9.8pt}} .svc span{{color:#475266;font-size:8.6pt;line-height:1.5}}
.how{{display:grid;gap:2.5mm;margin-bottom:7mm}} .how li{{display:flex;gap:5mm;align-items:flex-start}} .n{{flex:none;width:9mm;height:9mm;border-radius:50%;background:#102C54;color:#DCC79A;display:grid;place-items:center;font-weight:700}}
.how h4,.tx h4{{font-size:11pt;margin-bottom:1mm}} .how p,.tx p{{margin:0;color:#475266;font-size:9.5pt}}
.tx{{display:grid;grid-template-columns:1fr 1fr;gap:3mm;margin-bottom:6mm}} .tx li{{display:flex;gap:4mm;background:#fff;border:1px solid #E3DDD0;border-radius:3mm;padding:4mm}} .yr{{font-weight:700;color:#7D5F28;font-size:13pt}}
.ct{{background:#0C2344;color:#DCE3EE;border-radius:4mm;padding:5mm 7mm;display:grid;grid-template-columns:1fr 1fr;gap:3mm 8mm}} .ct h3{{grid-column:1/-1;color:#fff}} .ct span{{color:#DCC79A;font-weight:600;display:block;font-size:9pt}} .ct a{{color:#fff;text-decoration:none}}
.draft{{margin-top:8mm;border:1px solid #C5A466;border-radius:3mm;padding:3mm 4mm;color:#DCC79A;font-size:9.5pt;max-width:150mm}}
.note{{font-size:8.5pt;color:#5F687A;margin-top:6mm}} .pn{{position:absolute;bottom:10mm;inset-inline:20mm;display:flex;justify-content:space-between;font-size:8.5pt;color:#5F687A}}
</style></head><body>
<div class="pg cover">{B.mark(False)}<h1>{E(t["brand"])}</h1><p class="alt">{E(t["brand_alt"])}</p><span class="doc">{E(l["doc"])} · {l["year"]}</span>
<p class="tag">{E(t["tagline"])}</p>{draft}<div class="foot"><span>{E(t["footer_location"])}</span><span dir="ltr">{B.PHONE} · {B.EMAIL}</span></div></div>
<div class="pg"><div class="hd"><strong>{E(t["brand"])}</strong><span>{E(l["doc"])}</span></div>
<p class="eb">{E(c["overview_h"])}</p><h2>{E(c["lead"] or t["tagline"])}</h2>{"".join(f"<p class={chr(34)}lead{chr(34)}>{E(x)}</p>" if i == 0 else f"<p>{E(x)}</p>" for i, x in enumerate(c["overview"]))}
<div class="vm"><div><h3>{E(c["vision_h"])}</h3><p>{E(c["vision"])}</p></div><div><h3>{E(c["mission_h"])}</h3><p>{E(c["mission"])}</p></div></div>
<p class="eb">{E(c["values_h"])}</p><ul class="vals">{vals}</ul>
<div class="pn"><span>{E(t["brand"])}</span><span>2</span></div></div>
<div class="pg">{hd}<p class="eb">{E(c["services_h"])}</p><h2>{E(l["svc"])}</h2>{gh[0]}
<div class="pn"><span>{E(t["brand"])}</span><span>3</span></div></div>
<div class="pg">{hd}{gh[1]}{gh[2]}<div class="pn"><span>{E(t["brand"])}</span><span>4</span></div></div>
<div class="pg">{hd}<p class="eb">{E(c["how_h"])}</p><ol class="how">{how}</ol><p class="eb">{E(t["nav_taxes"])}</p><h2>{E(l["taxes"])}</h2><ul class="tx">{taxes}</ul>
<div class="ct"><h3>{E(l["contact"])}</h3><div><span>{E(t["phone"])} / WhatsApp</span><a dir="ltr" href="tel:{B.PHONE_HREF}">{B.PHONE}</a></div><div><span>{E(t["email"])}</span><a href="mailto:{B.EMAIL}">{B.EMAIL}</a></div>
<div><span>Instagram</span><a href="{B.INSTAGRAM}" dir="ltr"><bdi dir="ltr">{B.INSTAGRAM_HANDLE}</bdi></a></div><div><span>{E(l["web"])}</span><a dir="ltr" href="{B.SITE_URL}/{lang}/">{B.SITE_URL.replace("https://", "")}/{lang}/</a></div>
<div><span>{E(t["footer_location"])}</span>{E(HOURS[lang])}</div></div>
<p class="note">{E(l["note"])} {E(t["footer_disclaimer"])}</p><div class="pn"><span>{E(t["brand"])}</span><span>5</span></div></div>
</body></html>'''


if __name__ == '__main__':
    B.build_assets()
    for lang in B.ORDER:
        (OUT / f'profile-{lang}.html').write_text(page(lang))
    print('ok')
