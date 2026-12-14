# SEO and GEO implementation report

No rankings or AI citations can be promised; this is what the site gives search and answer engines.

## Implemented on every page (50 pages, both languages)

- Unique `<title>` and meta description (from the content brief where it gave one; written to the same
  pattern otherwise). One `<h1>`, ordered headings, semantic landmarks, breadcrumbs.
- `lang` + `dir` on `<html>`; canonical URL; `hreflang` for `ar`, `en` and `x-default` (Arabic).
- Open Graph and Twitter card tags with a branded 1200×630 image per language.
- JSON-LD: `Organization` + `ProfessionalService` (one `@id`, Abu Dhabi, area served UAE, both names,
  Instagram), `WebSite`, `WebPage`/`AboutPage`/`ContactPage`, `BreadcrumbList`; `Service` on the 7
  service pages; `Article` (with `citation` to the official sources) on the 8 articles; `ItemList` on
  Insights; `FAQPage` on the FAQ page (valid markup; Google now shows FAQ rich results mainly for
  government and health sites, so treat it as machine-readable context, not a rich-result promise).
  Phone and email are added automatically once configured.
- `sitemap.xml` with `xhtml:link` alternates and `lastmod`; `robots.txt` allowing all crawlers,
  naming the main AI crawlers (GPTBot, OAI-SearchBot, PerplexityBot, ClaudeBot, Google-Extended…);
  `llms.txt` summarising the entity, services and guides.
- Clean URLs (`/en/services/vat/`), relative internal links, no client-side rendering.
- Performance: no third-party requests, self-hosted subset fonts with `font-display: swap` and
  preload, ~56 KB CSS+JS, SVG icons, no images above the fold except inline SVG.

## Entity clarity (who Road One is)

Consistent name pair everywhere (روود ون للإستشارات الضريبية / Road One Tax Consultancy), city-level
location, what it does, who it serves (industries page), and what it is not: a footer statement and
`llms.txt` say it is a private advisory firm, not a government entity, and not an accredited
e-invoicing provider (per the brief).

## Topic clusters and internal links

| Cluster | Service page | Articles | FAQs |
|---|---|---|---|
| UAE VAT | /services/vat/ | VAT registration threshold; Seven common VAT mistakes | 4 |
| UAE Corporate Tax | /services/corporate-tax/, /services/tax-returns/ | Revenue vs taxable income; Small Business Relief 2029; New company checklist | 4 |
| Deadlines | (linked from CT, VAT, registration) | Tax deadline guide | 2 |
| E-invoicing | /services/einvoicing/ (with timeline) | E-invoicing 2027 phased rollout (with timeline) | 1 |
| Compliance & procedures | /services/tax-compliance/, /registration-updates/, /tax-notices/ | Preparing records for a compliance review | 1 |

Every service page links to its articles and FAQs; every article links to its service; the home
"at a glance" figures each link to the explaining article and the official source.

## Answer-oriented content

Articles use question-style headings with direct answers, show "Last reviewed" dates and cite FTA /
Ministry of Finance sources (as supplied, Arabic links on Arabic pages). Tax figures appear only where
the client's content states them with a source, and are labelled as general rules.

## Recommended next articles (priority order)

1. Corporate Tax registration deadlines for companies incorporated before March 2024 (by licence month).
2. Qualifying Free Zone Person: what qualifies and what doesn't.
3. VAT for e-commerce sellers in the UAE (marketplaces, imports, B2C).
4. Tax Groups for VAT and Corporate Tax: when they make sense.
5. Transfer pricing and related-party transactions for SMEs.
6. Choosing an e-invoicing Accredited Service Provider: a readiness checklist.
7. Excise Tax basics (only if the service is licensed and offered).
8. Glossary page: taxable supply, zero-rated vs exempt, TRN, tax period, taxable income (defined terms
   are strong answer-engine material).

Each needs the same review-and-source process as the current articles.

## After launch

Verify the domain in Google Search Console and Bing Webmaster Tools, submit the sitemap, check
hreflang and structured-data reports, keep one Google Business Profile with the same name/city, and
re-review articles whenever the FTA or Ministry of Finance publishes changes.
