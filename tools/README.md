# Building the Road One site

The pages in `ar/`, `en/`, `fr/` … and `assets/` are generated. Edit the sources, then rebuild.

- Content: `tools/content_*.py` (services, taxes, key dates, news, page copy), `tools/i18n.py` (UI strings and languages)
- Legacy page bodies kept from the original site: `src/legacy/`
- Styles and script: `src/css/base.css`, `src/css/premium.css`, `src/js/site.js`

```
pip install beautifulsoup4 lxml
python3 tools/build.py        # writes all pages, sitemap.xml, robots.txt, llms.txt
python3 tools/build.py --translate   # same, and first machine-translates any new English text (needs internet)
python3 tools/check_site.py   # links, anchors, meta, JSON-LD, hreflang checks
python3 tools/profile_pdf.py && node tools/pdf.js  # (optional) regenerate Company Profile PDFs, needs Playwright
```

## Every page in every language

Arabic and English are written by hand. Every other language (fr, es, de, zh, ru, hi, ur) gets **every** page:
the build renders the English page and `tools/translate_html.py` translates its text, so a page or section added
to the English content appears in all languages with the same design. Translations are stored in
`tools/translations/<lang>.json` (English → translation); existing hand translations (menus, legislative library,
service names) are reused. New text is machine-translated by `build.py --translate`, and the
`.github/workflows/translate.yml` workflow does this automatically whenever `tools/` or `src/` changes on main.
To fix a translation, edit its value in the JSON file and rebuild. These languages show the "AI draft" notice
that links to the reviewed Arabic and English pages.

`SITE_URL` in `tools/build.py` sets canonicals. Change it to `https://roadone.ae` once that domain serves the site over HTTPS.

The news ticker reads `assets/data/news-auto.json`, refreshed daily by `.github/workflows/news.yml` (Ministry of Finance RSS, official links only). Manual items live in `tools/content_taxes.py` (`NEWS`).

## Company Profile PDFs (all languages)

Arabic and English are the approved versions; the other seven are machine-translated drafts and say so on the cover and on the page.
Chinese, Hindi, Russian and Urdu need Noto fonts in `build/fonts/` (not committed):

```
mkdir -p build/fonts && cd build/fonts
for p in noto-sans-sc noto-sans-devanagari noto-sans noto-naskh-arabic; do npm pack @fontsource/$p && tar xzf fontsource-$p-*.tgz && mv package $p; done
cd ../.. && python3 tools/profile_pdf.py && node tools/pdf.js
```

## Connecting the enquiry forms to a CRM

All forms post the same lead record. Set `FORM_ENDPOINT` (and `FORM_FORMAT`, `json` or `form`) in `tools/build.py`, rebuild and publish.
While `FORM_ENDPOINT` is empty, enquiries open WhatsApp with the details filled in.

Fields sent: `name`, `mobile`, `email`, `company` (where asked), `service`, `message`, `consent`, `language`, `page`, `source` (`website`),
`form_id`, `submitted_at`, and when present `utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content`, `gclid`, `fbclid`,
`landing_page`, `referrer`. A `lead_submit` event is also pushed to `dataLayer` for Google Tag Manager.

Works with any endpoint that accepts a browser POST with CORS: a HubSpot/Zoho/Odoo/Bitrix24 webhook or web-to-lead URL, or a Make, Zapier
or n8n webhook that maps the fields into the CRM. Never put a private API key in the site: the endpoint must be one meant for public forms.
