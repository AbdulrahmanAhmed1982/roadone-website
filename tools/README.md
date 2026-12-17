# Building the Road One site

The pages in `ar/`, `en/`, `fr/` … and `assets/` are generated. Edit the sources, then rebuild.

- Content: `tools/content_*.py` (services, taxes, key dates, news, page copy), `tools/i18n.py` (UI strings and languages)
- Legacy page bodies kept from the original site: `src/legacy/`
- Styles and script: `src/css/base.css`, `src/css/premium.css`, `src/js/site.js`

```
pip install beautifulsoup4
python3 tools/build.py        # writes all pages, sitemap.xml, robots.txt, llms.txt
python3 tools/check_site.py   # links, anchors, meta, JSON-LD, hreflang checks
python3 tools/profile_pdf.py && node tools/pdf.js  # (optional) regenerate Company Profile PDFs, needs Playwright
```

`SITE_URL` in `tools/build.py` sets canonicals. Change it to `https://roadone.ae` once that domain serves the site over HTTPS.

The news ticker reads `assets/data/news-auto.json`, refreshed daily by `.github/workflows/news.yml` (Ministry of Finance RSS, official links only). Manual items live in `tools/content_taxes.py` (`NEWS`).
