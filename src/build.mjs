// Road One — static site generator. Zero dependencies: `node src/build.mjs`.
// Reads config/site.json, src/copy.mjs and content/extracted.{ar,en}.json, writes dist/.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { copy, serviceSlugs, articleSlugs, serviceLinks, articleService, faqOmitted, icons as serviceIcons } from './copy.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIST = path.resolve(ROOT, process.env.RO_OUT || 'dist');
const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'config/site.json'), 'utf8'));
if (process.env.RO_WHATSAPP) cfg.whatsapp = process.env.RO_WHATSAPP; // for testing only
if (process.env.RO_OUT) cfg._out = process.env.RO_OUT;
const data = {
  ar: JSON.parse(fs.readFileSync(path.join(ROOT, 'content/extracted.ar.json'), 'utf8')),
  en: JSON.parse(fs.readFileSync(path.join(ROOT, 'content/extracted.en.json'), 'utf8')),
};
const LANGS = ['ar', 'en'];
const SITE = cfg.siteUrl.replace(/\/$/, '');
const BUILD_ID = Date.now().toString(36);

// ---------- helpers ----------
const esc = (s = '') => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const pad = (n) => String(n).padStart(2, '0');
const waDigits = (cfg.whatsapp || '').replace(/\D/g, '');
const hasWa = waDigits.length >= 8;
const waDisplay = waDigits.startsWith('971') && waDigits.length === 12 ? `+971 ${waDigits.slice(3, 5)} ${waDigits.slice(5, 8)} ${waDigits.slice(8)}` : `+${waDigits}`;

function fmtDate(iso, lang) {
  return new Intl.DateTimeFormat(lang === 'ar' ? 'ar-AE-u-nu-latn' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric' }).format(new Date(iso + 'T00:00:00Z'));
}

// Every page knows its own URL path (e.g. "ar/services/vat/"), so links are relative and
// the site works on any host or sub-folder.
function makeLinker(pagePath) {
  const depth = pagePath.split('/').filter(Boolean).length;
  const up = depth ? '../'.repeat(depth) : './';
  return (target) => (target === '' ? up : up + target);
}

const ICONS = {
  arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  check: '<path d="M20 6 9 17l-5-5"/>',
  chevron: '<path d="m6 9 6 6 6-6"/>',
  menu: '<path d="M4 7h16M4 12h16M4 17h16"/>',
  close: '<path d="M6 6l12 12M18 6 6 18"/>',
  building: '<path d="M4 21V5a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v16M16 9h2a2 2 0 0 1 2 2v10M8 7h4M8 11h4M8 15h4M2 21h20"/>',
  file: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
  receipt: '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
  invoice: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9h4M7 13h10M7 16h6M15 8l2 2 3-3"/>',
  search: '<circle cx="11" cy="11" r="6"/><path d="m20 20-4.3-4.3M9 11h4"/>',
  refresh: '<path d="M20 11a8 8 0 0 0-14.9-3M4 4v4h4M4 13a8 8 0 0 0 14.9 3M20 20v-4h-4"/>',
  bell: '<path d="M6 8a6 6 0 1 1 12 0c0 7 3 9 3 9H3s3-2 3-9M10.3 21a1.9 1.9 0 0 0 3.4 0"/>',
  compass: '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>',
  calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
  lock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
  pin: '<path d="M12 21s-7-6.2-7-12a7 7 0 0 1 14 0c0 5.8-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
  mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
  phone: '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  id: '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2"/><path d="M6 16c.6-1.5 1.7-2 3-2s2.4.5 3 2M15 10h3M15 13h3"/>',
  instagram: '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".8" fill="currentColor"/>',
  external: '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
  rocket: '<path d="M5 15c-1.5 1.5-2 5-2 5s3.5-.5 5-2M9 13l2 2M14.5 3.5C18 3 21 6 20.5 9.5L13 17l-6-6z"/><circle cx="15" cy="9" r="1.5"/>',
  store: '<path d="M4 9h16l-1-5H5zM4 9v11h16V9M9 20v-6h6v6M4 9a2.7 2.7 0 0 0 5.3 0 2.7 2.7 0 0 0 5.4 0 2.7 2.7 0 0 0 5.3 0"/>',
  cart: '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.5 12h11.5l2-8H6.2"/>',
  factory: '<path d="M3 21V11l5 3V11l5 3V8l5 3V3h3v18zM7 17h2M12 17h2M17 17h2"/>',
  briefcase: '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 13h18"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
};
const DIRECTIONAL = new Set(['arrow', 'external']);
const icon = (name, cls = '') => `<svg class="icon${DIRECTIONAL.has(name) ? ' icon-dir' : ''}${cls ? ' ' + cls : ''}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">${ICONS[name]}</svg>`;
const waIcon = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 20l1.2-3.9A8.5 8.5 0 1 1 8 19z"/><path d="M9 8.5c.2 2.9 3.6 6.3 6.5 6.5l1-1.6-2-1-1 .8a5 5 0 0 1-2.7-2.7l.8-1-1-2z" fill="currentColor" stroke="none"/></svg>';
// Official mark (vector, traced from the supplied logo file). MARK = brand gradient, for light backgrounds;
// MARK_MONO = currentColor, for dark backgrounds (footer).
const MARK_SRC = fs.readFileSync(path.join(ROOT, 'src/assets/img/mark.svg'), 'utf8');
const MARK_MONO = MARK_SRC.replace('<svg ', '<svg class="mark" ');
const MARK = MARK_SRC.replace('<svg ', '<svg class="mark mark--color" ').replace('fill="currentColor"', 'fill="url(#ro-mark-g)"')
  .replace('aria-hidden="true">', 'aria-hidden="true"><defs><linearGradient id="ro-mark-g" x1="0.3" y1="0" x2="0.62" y2="1"><stop offset="0" stop-color="#001C54"/><stop offset=".5" stop-color="#0A4FA6"/><stop offset="1" stop-color="#00B2F3"/></linearGradient></defs>');
const industryIcons = ['rocket', 'store', 'cart', 'factory', 'briefcase', 'globe'];

// ---------- shared content selectors ----------
const svc = (lang, i) => ({ ...data[lang].services[i], slug: serviceSlugs[i], icon: serviceIcons[i], summary: copy[lang].serviceSummaries[i] });
const allServices = (lang) => serviceSlugs.map((_, i) => svc(lang, i));
const art = (lang, i) => ({ ...data[lang].articles[i], slug: articleSlugs[i], index: i });
const allArticles = (lang) => articleSlugs.map((_, i) => art(lang, i));
const faqList = (lang) => data[lang].faq.map((f, i) => ({ ...f, i })).filter((f) => !(f.i in faqOmitted));
const stripLabel = (s) => s.replace(/^[«“"]|[»”"]$/g, '');

// ---------- page registry ----------
const pages = [];
function addPage(key, rel, render, meta = {}) {
  for (const lang of LANGS) pages.push({ key, lang, rel, path: `${lang}/${rel}`, render, meta });
}

// ---------- layout ----------
function head({ lang, path: p, title, description, ogType = 'website', jsonld = [], href, extraHead = '' }) {
  const t = copy[lang];
  const relPath = p.slice(3);
  const url = `${SITE}/${p}`;
  const alt = (l) => `${SITE}/${l}/${relPath}`;
  const font = lang === 'ar' ? ['plex-arabic-400', 'plex-arabic-600'] : ['plex-latin-400', 'plex-latin-600'];
  return `<!DOCTYPE html>
<html lang="${t.locale}" dir="${t.dir}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>document.documentElement.classList.add('js')</script>
<title>${esc(title)}</title>
<meta name="description" content="${esc(description)}">
<link rel="canonical" href="${url}">
<link rel="alternate" hreflang="ar" href="${alt('ar')}">
<link rel="alternate" hreflang="en" href="${alt('en')}">
<link rel="alternate" hreflang="x-default" href="${alt(cfg.defaultLang)}">
<meta property="og:type" content="${ogType}">
<meta property="og:site_name" content="${esc(t.brand)}">
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(description)}">
<meta property="og:url" content="${url}">
<meta property="og:image" content="${SITE}/assets/img/og-${lang}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="${esc(t.brand + ' — ' + t.tagline)}">
<meta property="og:locale" content="${lang === 'ar' ? 'ar_AE' : 'en_AE'}">
<meta property="og:locale:alternate" content="${lang === 'ar' ? 'en_AE' : 'ar_AE'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#102C54">
<link rel="icon" href="${href('assets/img/favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="${href('assets/img/favicon-32.png')}" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="${href('assets/img/apple-touch-icon.png')}">
${font.map((f) => `<link rel="preload" href="${href(`assets/fonts/${f}.woff2`)}" as="font" type="font/woff2" crossorigin>`).join('\n')}
<link rel="stylesheet" href="${href('assets/css/site.css')}?v=${BUILD_ID}">
${extraHead}
${jsonld.map((j) => `<script type="application/ld+json">${JSON.stringify(j).replace(/</g, '\\u003c')}</script>`).join('\n')}
</head>`;
}

function header(ctx) {
  const { lang, href, key } = ctx;
  const t = copy[lang];
  const other = t.other;
  const navItems = [['home', ''], ['about', 'about/'], ['services', 'services/'], ['insights', 'insights/'], ['faq', 'faq/'], ['contact', 'contact/']];
  const isCurrent = (k) => key === k || (k === 'services' && key.startsWith('service:')) || (k === 'insights' && key.startsWith('article:'));
  const nav = navItems.map(([k, r]) => `<li><a href="${href(`${lang}/${r}`)}"${isCurrent(k) ? ' aria-current="page"' : ''}>${esc(t.nav[k])}</a></li>`).join('');
  const switchHref = href(`${other}/${ctx.rel}`);
  const langLink = `<a class="lang-switch" href="${switchHref}" hreflang="${other}" lang="${other}" data-lang-switch="${other}" aria-label="${esc(t.switchTo)}">${icon('globe')}<span>${esc(t.otherLabel)}</span></a>`;
  return `<a class="skip-link" href="#main">${esc(t.skip)}</a>
<div class="announce"><div class="container announce-inner"><p>${esc(t.announce)}</p>${langLink}</div></div>
<header class="site-header" data-header>
  <div class="container header-inner">
    <a class="brand" href="${href(`${lang}/`)}" aria-label="${esc(t.brand)} — ${esc(t.nav.home)}">
      ${MARK}
      <span class="brand-text"><span class="brand-name">${esc(t.brand)}</span><span class="brand-alt" lang="${other}">${esc(t.brandSecondary)}</span></span>
    </a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav" data-menu-toggle>
      <span class="menu-open">${icon('menu')}<span>${esc(t.menu)}</span></span><span class="menu-close">${icon('close')}<span>${esc(t.close)}</span></span>
    </button>
    <nav class="site-nav" id="site-nav" aria-label="${lang === 'ar' ? 'القائمة الرئيسية' : 'Main'}" data-nav>
      <ul>${nav}</ul>
      <div class="nav-actions">
        ${langLink.replace('class="lang-switch"', 'class="lang-switch lang-switch--nav"')}
        <a class="btn btn-gold" href="${href(`${lang}/book-consultation/`)}">${esc(t.nav.book)}</a>
      </div>
    </nav>
  </div>
</header>`;
}

function footer(ctx) {
  const { lang, href } = ctx;
  const t = copy[lang];
  const f = t.footer;
  const year = new Date().getFullYear();
  const svcLinks = allServices(lang).map((s) => `<li><a href="${href(`${lang}/services/${s.slug}/`)}">${esc(s.title)}</a></li>`).join('');
  const company = [['about', 'about/'], ['industries', 'industries/'], ['insights', 'insights/'], ['faq', 'faq/'], ['book', 'book-consultation/'], ['contact', 'contact/']]
    .map(([k, r]) => `<li><a href="${href(`${lang}/${r}`)}">${esc(t.nav[k])}</a></li>`).join('');
  const contactItems = [
    `<li>${icon('pin')}<span>${esc(t.location)}</span></li>`,
    `<li>${icon('instagram')}<a href="https://www.instagram.com/${esc(cfg.instagram)}/" rel="noopener" target="_blank"><bdi dir="ltr">@${esc(cfg.instagram)}</bdi></a></li>`,
    cfg.email ? `<li>${icon('mail')}<a href="mailto:${esc(cfg.email)}">${esc(cfg.email)}</a></li>` : '',
    cfg.phone ? `<li>${icon('phone')}<a href="tel:${esc(cfg.phone.replace(/\s/g, ''))}" dir="ltr">${esc(cfg.phone)}</a></li>` : '',
    cfg.hours[lang] ? `<li>${icon('clock')}<span>${esc(cfg.hours[lang])}</span></li>` : '',
    hasWa ? `<li>${waIcon}<a href="https://wa.me/${waDigits}" rel="noopener" target="_blank">${esc(t.whatsappShort)}</a></li>` : '',
  ].join('');
  return `<footer class="site-footer">
  <div class="container footer-grid">
    <div class="footer-brand">
      <a class="brand brand--light" href="${href(`${lang}/`)}">${MARK_MONO}<span class="brand-text"><span class="brand-name">${esc(t.brand)}</span><span class="brand-alt" lang="${t.other}">${esc(t.brandSecondary)}</span></span></a>
      <p>${esc(f.about)}</p>
      <ul class="footer-contact">${contactItems}</ul>
    </div>
    <div><h2 class="footer-h">${esc(f.services)}</h2><ul class="footer-links">${svcLinks}</ul></div>
    <div><h2 class="footer-h">${esc(f.company)}</h2><ul class="footer-links">${company}</ul></div>
  </div>
  <div class="container footer-base">
    <p class="footer-disclaimer">${esc(f.disclaimer)}</p>
    <div class="footer-meta">
      <p>© ${year} ${esc(t.brand)}. ${esc(f.rights)}${cfg.licence ? ` · ${esc(t.contact.licence)} ${esc(cfg.licence)}` : ''}</p>
      <ul><li><a href="${href(`${lang}/privacy/`)}">${esc(t.pages.privacy.title)}</a></li><li><a href="${href(`${lang}/terms/`)}">${esc(t.pages.terms.title)}</a></li></ul>
    </div>
  </div>
</footer>
${hasWa ? `<a class="wa-float" href="https://wa.me/${waDigits}" rel="noopener" target="_blank" aria-label="${esc(t.whatsapp)}">${waIcon}</a>` : ''}`;
}

function layout(ctx, body) {
  const t = copy[ctx.lang];
  const pageConfig = {
    lang: ctx.lang, whatsapp: hasWa ? waDigits : '', endpoint: cfg.formEndpoint || '',
    form: { ...t.form.errors, notConnected: t.form.notConnected, whatsappOpened: t.form.whatsappOpened, error: t.form.error, sending: t.form.sending, success: data[ctx.lang].formSuccess, waIntro: t.form.waIntro },
  };
  return `${head(ctx)}
<body>
${header(ctx)}
<main id="main" tabindex="-1">
${body}
</main>
${footer(ctx)}
<script>window.RO=${JSON.stringify(pageConfig).replace(/</g, '\\u003c')};</script>
<script src="${ctx.href('assets/js/site.js')}?v=${BUILD_ID}" defer></script>
</body>
</html>`;
}

// ---------- shared components ----------
function breadcrumbs(ctx, trail) {
  const t = copy[ctx.lang];
  const items = [[t.breadcrumbHome, `${ctx.lang}/`], ...trail];
  const html = `<nav class="breadcrumbs" aria-label="${ctx.lang === 'ar' ? 'مسار التنقل' : 'Breadcrumb'}"><ol>${items
    .map(([name, r], i) => (i === items.length - 1 ? `<li><span aria-current="page">${esc(name)}</span></li>` : `<li><a href="${ctx.href(r)}">${esc(name)}</a></li>`))
    .join('')}</ol></nav>`;
  const ld = {
    '@context': 'https://schema.org', '@type': 'BreadcrumbList',
    itemListElement: items.map(([name, r], i) => ({ '@type': 'ListItem', position: i + 1, name, item: `${SITE}/${r}` })),
  };
  return { html, ld };
}

function pageHero(ctx, { eyebrow, title, lead, trail, actions = '', aside = '', cls = '' }) {
  const bc = breadcrumbs(ctx, trail);
  ctx.jsonld.push(bc.ld);
  return `<section class="page-hero ${cls}">
  <div class="container page-hero-grid">
    <div class="page-hero-main">
      ${bc.html}
      ${eyebrow ? `<p class="eyebrow">${esc(eyebrow)}</p>` : ''}
      <h1>${esc(title)}</h1>
      ${lead ? `<p class="lead">${esc(lead)}</p>` : ''}
      ${actions}
    </div>
    ${aside}
  </div>
  <svg class="hero-road-line" viewBox="0 0 1200 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 110 C 400 110, 700 90, 1200 10"/></svg>
</section>`;
}

function waButton(ctx, cls = 'btn btn-outline') {
  if (!hasWa) return '';
  return `<a class="${cls}" href="https://wa.me/${waDigits}" rel="noopener" target="_blank">${waIcon}<span>${esc(copy[ctx.lang].whatsapp)}</span></a>`;
}

function serviceRows(ctx, list = allServices(ctx.lang)) {
  const t = copy[ctx.lang];
  return `<ol class="service-list">${list.map((s, i) => `<li class="service-row reveal">
  <a href="${ctx.href(`${ctx.lang}/services/${s.slug}/`)}">
    <span class="service-num">${pad(serviceSlugs.indexOf(s.slug) + 1)}</span>
    <span class="service-icon">${icon(s.icon)}</span>
    <span class="service-body"><span class="service-title">${esc(s.title)}</span><span class="service-summary">${esc(s.summary)}</span></span>
    <span class="service-more"><span class="sr-only">${esc(t.learnMore)}: ${esc(s.title)}</span>${icon('arrow')}</span>
  </a></li>`).join('')}</ol>`;
}

function articleCards(ctx, list, { compact = false } = {}) {
  const t = copy[ctx.lang];
  const date = fmtDate(cfg.reviewedDate, ctx.lang);
  return `<ul class="article-grid${compact ? ' article-grid--compact' : ''}">${list.map((a) => `<li class="article-card reveal" data-category="${esc(a.category)}">
  <p class="article-cat">${esc(a.category)}</p>
  <h3><a href="${ctx.href(`${ctx.lang}/insights/${a.slug}/`)}">${esc(a.title)}</a></h3>
  <p class="article-date">${esc(t.reviewed)}: <time datetime="${cfg.reviewedDate}">${esc(date)}</time></p>
  <span class="article-arrow">${icon('arrow')}</span>
</li>`).join('')}</ul>`;
}

function faqAccordion(ctx, list) {
  return `<div class="faq-list">${list.map((f) => `<details class="faq-item">
  <summary><span>${esc(f.q)}</span>${icon('chevron', 'faq-chev')}</summary>
  <div class="faq-answer"><p>${esc(f.a)}</p></div>
</details>`).join('')}</div>`;
}

function processSteps(ctx) {
  const steps = data[ctx.lang].journey;
  return `<ol class="road-steps">${steps.map((s, i) => `<li class="road-step reveal">
  <span class="road-node" aria-hidden="true">${i + 1}</span>
  <h3>${esc(s.title)}</h3>
  <p>${esc(s.text)}</p>
</li>`).join('')}</ol>`;
}

function timeline(ctx) {
  const t = copy[ctx.lang];
  return `<section class="timeline-block" aria-labelledby="tl-${ctx.lang}">
  <h2 id="tl-${ctx.lang}" class="h3">${esc(t.service.timelineTitle)}</h2>
  <ol class="timeline">${t.timeline.map((e) => `<li><span class="tl-date">${esc(e.d)}</span><span class="tl-what">${esc(e.t)}</span><span class="tl-who">${esc(e.s)}</span></li>`).join('')}</ol>
  <p class="small muted">${esc(t.service.timelineNote)} <a href="${t.timelineSource[ctx.lang]}" rel="noopener" target="_blank">${esc(ctx.lang === 'ar' ? 'وزارة المالية' : 'Ministry of Finance')}${icon('external', 'icon-sm')}</a></p>
</section>`;
}

let formCount = 0;
function enquiryForm(ctx, { variant = 'full', preselect = '' } = {}) {
  const t = copy[ctx.lang];
  const f = t.form;
  const id = `f${++formCount}`;
  const services = allServices(ctx.lang);
  const ready = hasWa || cfg.formEndpoint;
  const field = (name, label, inner, { req = false, hint = '' } = {}) => `<div class="field" data-field="${name}">
    <label for="${id}-${name}">${esc(label)}${req ? ` <span class="req" aria-hidden="true">*</span>` : ` <span class="opt">(${esc(f.optional)})</span>`}</label>
    ${hint ? `<p class="hint" id="${id}-${name}-hint">${esc(hint)}</p>` : ''}
    ${inner}
    <p class="field-error" id="${id}-${name}-err" hidden></p>
  </div>`;
  const input = (name, type, req, extra = '') => `<input id="${id}-${name}" name="${name}" type="${type}"${req ? ' required aria-required="true"' : ''} aria-describedby="${id}-${name}-err" ${extra}>`;
  const svcSelect = `<select id="${id}-service" name="service" required aria-required="true" aria-describedby="${id}-service-err">
      <option value="">${esc(f.choose)}…</option>
      ${services.map((s) => `<option value="${esc(s.title)}"${preselect === s.slug ? ' selected' : ''}>${esc(s.title)}</option>`).join('')}
      <option value="${esc(f.general)}">${esc(f.general)}</option>
    </select>`;
  const full = variant === 'full';
  return `<form class="enquiry-form${full ? '' : ' enquiry-form--short'}" data-enquiry-form novalidate aria-labelledby="${id}-title">
  <h2 class="form-title" id="${id}-title">${esc(full ? f.title : f.short)}</h2>
  ${ready ? '' : `<p class="form-notice" role="note">${icon('lock')}<span>${esc(f.notConnected)} <a href="https://www.instagram.com/${esc(cfg.instagram)}/" rel="noopener" target="_blank"><bdi dir="ltr">@${esc(cfg.instagram)}</bdi></a></span></p>`}
  <div class="form-summary" role="alert" tabindex="-1" hidden></div>
  <div class="form-grid">
    ${field('name', f.name, input('name', 'text', true, 'autocomplete="name"'), { req: true })}
    ${full ? field('business', f.business, input('business', 'text', false, 'autocomplete="organization"')) : ''}
    ${field('mobile', f.mobile, input('mobile', 'tel', true, 'autocomplete="tel" inputmode="tel" dir="ltr" placeholder="+971"'), { req: true })}
    ${field('email', f.email, input('email', 'email', true, 'autocomplete="email" dir="ltr" spellcheck="false"'), { req: true })}
    ${full ? field('emirate', f.emirate, `<select id="${id}-emirate" name="emirate" aria-describedby="${id}-emirate-err"><option value="">${esc(f.choose)}…</option>${f.emirates.map((e) => `<option>${esc(e)}</option>`).join('')}</select>`) : ''}
    ${field('service', f.service, svcSelect, { req: true })}
    <div class="field field--wide" data-field="message">
      <label for="${id}-message">${esc(f.message)} <span class="req" aria-hidden="true">*</span></label>
      <p class="hint" id="${id}-message-hint">${esc(f.messageHint)}</p>
      <textarea id="${id}-message" name="message" rows="${full ? 5 : 3}" required aria-required="true" aria-describedby="${id}-message-hint ${id}-message-err"></textarea>
      <p class="field-error" id="${id}-message-err" hidden></p>
    </div>
    ${full ? `<fieldset class="field field--wide" data-field="contact"><legend>${esc(f.contactPref)} <span class="opt">(${esc(f.optional)})</span></legend><div class="choice-row">${f.prefs.map((p, i) => `<label class="choice"><input type="radio" name="contact" value="${esc(p)}"${i === 0 ? ' checked' : ''}><span>${esc(p)}</span></label>`).join('')}</div></fieldset>` : ''}
    <div class="field field--wide" data-field="consent">
      <label class="choice choice--consent"><input id="${id}-consent" type="checkbox" name="consent" required aria-required="true" aria-describedby="${id}-consent-err"><span>${esc(f.consent)} <a href="${ctx.href(`${ctx.lang}/privacy/`)}">${esc(f.privacyLink)}</a>. <span class="req" aria-hidden="true">*</span></span></label>
      <p class="field-error" id="${id}-consent-err" hidden></p>
    </div>
  </div>
  <div class="form-actions">
    <button class="btn btn-primary btn-lg" type="submit"${ready ? '' : ' disabled aria-disabled="true"'}>${hasWa && !cfg.formEndpoint ? waIcon : ''}<span>${esc(hasWa && !cfg.formEndpoint ? f.submitWhatsapp : f.submit)}</span></button>
    <p class="small muted">${esc(f.disclaimer)}</p>
  </div>
  <div class="form-status" role="status" aria-live="polite"></div>
</form>`;
}

function ctaBand(ctx, { title, text, form = true, preselect = '' } = {}) {
  const t = copy[ctx.lang];
  return `<section class="section cta-band" aria-labelledby="cta-${ctx.key.replace(/\W/g, '')}">
  <div class="container cta-grid">
    <div class="cta-copy">
      <p class="eyebrow eyebrow--light">${esc(t.nav.book)}</p>
      <h2 id="cta-${ctx.key.replace(/\W/g, '')}">${esc(title || t.home.ctaTitle)}</h2>
      <p class="lead">${esc(text || t.home.ctaText)}</p>
      <div class="btn-row">${form ? '' : `<a class="btn btn-gold btn-lg" href="${ctx.href(`${ctx.lang}/book-consultation/`)}">${esc(t.nav.book)}</a>`}${waButton(ctx, 'btn btn-outline-light')}</div>
      <ol class="cta-steps">${data[ctx.lang].journey.map((s) => `<li>${esc(s.title)}</li>`).join('')}</ol>
    </div>
    ${form ? `<div class="cta-form">${enquiryForm(ctx, { variant: 'short', preselect })}</div>` : ''}
  </div>
</section>`;
}

function placeholder(ctx, label) {
  if (!cfg.showPlaceholders) return '';
  return `<span class="tbc" title="${esc(label)}">${esc(copy[ctx.lang].tbc)}</span>`;
}

// ---------- structured data ----------
const ORG_ID = `${SITE}/#organization`;
function orgLd() {
  const o = {
    '@context': 'https://schema.org',
    '@type': ['Organization', 'ProfessionalService'],
    '@id': ORG_ID,
    name: copy.en.brand,
    alternateName: copy.ar.brand,
    url: `${SITE}/`,
    logo: `${SITE}/assets/img/logo.png`,
    image: `${SITE}/assets/img/og-en.png`,
    description: copy.en.footer.about,
    slogan: copy.en.tagline,
    address: { '@type': 'PostalAddress', addressLocality: 'Abu Dhabi', addressCountry: 'AE' },
    areaServed: { '@type': 'Country', name: 'United Arab Emirates' },
    knowsAbout: ['UAE Corporate Tax', 'UAE Value Added Tax (VAT)', 'UAE e-invoicing', 'Tax registration', 'Tax returns', 'Tax compliance review'],
    knowsLanguage: ['ar', 'en'],
    sameAs: [`https://www.instagram.com/${cfg.instagram}/`],
  };
  if (cfg.email) o.email = cfg.email;
  if (cfg.phone) o.telephone = cfg.phone;
  if (cfg.openingHours) o.openingHoursSpecification = [{ '@type': 'OpeningHoursSpecification', dayOfWeek: cfg.openingHours.days.map((d) => `https://schema.org/${d}`), opens: cfg.openingHours.opens, closes: cfg.openingHours.closes }];
  return o;
}
function webPageLd(ctx, title, description, type = 'WebPage') {
  return { '@context': 'https://schema.org', '@type': type, '@id': `${SITE}/${ctx.path}#webpage`, url: `${SITE}/${ctx.path}`, name: title, description, inLanguage: ctx.lang, isPartOf: { '@id': `${SITE}/#website` }, about: { '@id': ORG_ID }, dateModified: cfg.reviewedDate };
}

// ---------- pages ----------
function homePage(ctx) {
  const t = copy[ctx.lang];
  const h = t.home;
  const L = ctx.lang;
  ctx.jsonld.push(orgLd(), { '@context': 'https://schema.org', '@type': 'WebSite', '@id': `${SITE}/#website`, url: `${SITE}/`, name: t.brand, alternateName: copy[t.other].brand, inLanguage: ['ar', 'en'], publisher: { '@id': ORG_ID } });
  const services = allServices(L);
  const latest = [art(L, 4), art(L, 2), art(L, 1)];
  const faqs = faqList(L).slice(0, 5);
  const date = fmtDate(cfg.reviewedDate, L);
  const vis = h.visual;

  return `
<section class="hero">
  <div class="container hero-grid">
    <div class="hero-copy">
      <p class="eyebrow">${esc(h.eyebrow)}</p>
      <h1>${esc(h.h1)}</h1>
      <p class="lead">${esc(h.lead)}</p>
      <div class="btn-row">
        <a class="btn btn-gold btn-lg" href="${ctx.href(`${L}/book-consultation/`)}">${esc(h.ctaPrimary)}${icon('arrow')}</a>
        <a class="btn btn-outline btn-lg" href="${ctx.href(`${L}/services/`)}">${esc(h.ctaSecondary)}</a>
      </div>
      ${hasWa ? `<p class="hero-wa">${waButton(ctx, 'link-wa')}</p>` : ''}
    </div>
    <div class="hero-visual" role="group" aria-label="${esc(vis.label)}">
      <svg class="road" viewBox="0 0 560 560" aria-hidden="true" focusable="false">
        <g class="road-grid">${Array.from({ length: 9 }, (_, i) => `<line x1="0" x2="560" y1="${62 * i + 24}" y2="${62 * i + 24}"/>`).join('')}</g>
        <g class="road-bars"><rect x="402" y="208" width="34" height="352" rx="2"/><rect x="452" y="148" width="34" height="412" rx="2"/><rect x="502" y="88" width="34" height="472" rx="2"/></g>
        <path class="road-body" d="M-10 560 C 120 430, 250 250, 372 40 L 412 40 C 330 250, 250 430, 190 560 Z"/>
        <path class="road-dash" d="M 90 560 C 190 430, 290 250, 392 40"/>
      </svg>
      <div class="hero-visual-content">
        <p class="hv-label">${icon('calendar')}${esc(vis.label)}</p>
        <ul class="milestones">${vis.items.map((m, i) => `<li class="milestone m${i + 1}"><span class="ms-k">${esc(m.k)}</span><span class="ms-v">${esc(m.v)}</span></li>`).join('')}</ul>
        <p class="hv-note">${esc(vis.note)}</p>
      </div>
    </div>
  </div>
  <div class="container">
    <ul class="value-strip">${h.values.map((v, i) => `<li>${icon(['compass', 'calendar', 'lock'][i])}<span>${esc(v)}</span></li>`).join('')}</ul>
  </div>
</section>

<section class="section approach" aria-labelledby="approach-h">
  <div class="container approach-grid">
    <div class="approach-lead reveal">
      <p class="eyebrow">${esc(h.approachEyebrow)}</p>
      <p class="pull">${esc(h.approach)}</p>
      <p class="tagline-mark">${esc(t.tagline)}</p>
    </div>
    <div class="approach-why">
      <h2 id="approach-h">${esc(h.whyTitle)}</h2>
      <ol class="why-list">${h.why.map(([k, v], i) => `<li class="reveal"><span class="why-num">${pad(i + 1)}</span><h3>${esc(k)}</h3><p>${esc(v)}</p></li>`).join('')}</ol>
    </div>
  </div>
</section>

<section class="section services-section" id="services" aria-labelledby="services-h">
  <div class="container">
    <div class="section-head">
      <div><p class="eyebrow">${esc(h.servicesEyebrow)}</p><h2 id="services-h">${esc(h.servicesTitle)}</h2></div>
      <div><p class="lead">${esc(h.servicesLead)}</p><a class="link-arrow" href="${ctx.href(`${L}/services/`)}">${esc(h.allServices)}${icon('arrow')}</a></div>
    </div>
    ${serviceRows(ctx, services)}
  </div>
</section>

<section class="section glance" aria-labelledby="glance-h">
  <div class="container">
    <div class="section-head section-head--light">
      <div><p class="eyebrow eyebrow--light">${esc(h.glanceEyebrow)}</p><h2 id="glance-h">${esc(h.glanceTitle)}</h2></div>
      <div><p class="lead">${esc(h.glanceLead)}</p><p class="small">${esc(t.reviewed)}: <time datetime="${cfg.reviewedDate}">${esc(date)}</time></p></div>
    </div>
    <ul class="figures">${h.glance.map((g) => `<li class="figure reveal">
      <p class="fig-n"><span dir="ltr">${esc(g.n)}</span>${g.unit ? `<span class="fig-unit">${esc(g.unit)}</span>` : ''}</p>
      <h3>${esc(g.k)}</h3>
      <p>${esc(g.d)}</p>
      <p class="fig-links"><a href="${ctx.href(`${L}/insights/${articleSlugs[g.a]}/`)}">${esc(t.readArticle)}${icon('arrow')}</a><a href="${g.src[L]}" rel="noopener" target="_blank">${esc(h.source)}: ${esc(g.srcName)}${icon('external', 'icon-sm')}</a></p>
    </li>`).join('')}</ul>
  </div>
</section>

<section class="section process" aria-labelledby="process-h">
  <div class="container">
    <div class="section-head">
      <div><p class="eyebrow">${esc(h.processEyebrow)}</p><h2 id="process-h">${esc(h.processTitle)}</h2></div>
    </div>
    ${processSteps(ctx)}
  </div>
</section>

<section class="section know" aria-labelledby="know-h">
  <div class="container know-grid reveal">
    <div class="know-figure" aria-hidden="true"><span dir="ltr">375,000</span><span dir="ltr">187,500</span></div>
    <div>
      <h2 id="know-h" class="h3">${esc(h.knowTitle)}</h2>
      <p>${esc(h.knowText)}</p>
      <a class="link-arrow" href="${ctx.href(`${L}/insights/${articleSlugs[0]}/`)}">${esc(h.knowCta)}${icon('arrow')}</a>
    </div>
  </div>
</section>

<section class="section industries" aria-labelledby="ind-h">
  <div class="container">
    <div class="section-head">
      <div><p class="eyebrow">${esc(h.industriesEyebrow)}</p><h2 id="ind-h">${esc(h.industriesTitle)}</h2></div>
      <div><a class="link-arrow" href="${ctx.href(`${L}/industries/`)}">${esc(t.nav.industries)}${icon('arrow')}</a></div>
    </div>
    ${industryGrid(ctx)}
  </div>
</section>

<section class="section insights" aria-labelledby="ins-h">
  <div class="container">
    <div class="section-head">
      <div><p class="eyebrow">${esc(h.insightsEyebrow)}</p><h2 id="ins-h">${esc(h.insightsTitle)}</h2></div>
      <div><a class="link-arrow" href="${ctx.href(`${L}/insights/`)}">${esc(h.allInsights)}${icon('arrow')}</a></div>
    </div>
    ${articleCards(ctx, latest)}
  </div>
</section>

<section class="section faq-section" aria-labelledby="faq-h">
  <div class="container faq-grid">
    <div><h2 id="faq-h">${esc(h.faqTitle)}</h2><a class="link-arrow" href="${ctx.href(`${L}/faq/`)}">${esc(h.allFaq)}${icon('arrow')}</a></div>
    ${faqAccordion(ctx, faqs)}
  </div>
</section>

${ctaBand(ctx)}`;
}

function industryGrid(ctx) {
  return `<ul class="industry-grid">${data[ctx.lang].industries.map((x, i) => `<li class="reveal">${icon(industryIcons[i])}<h3>${esc(x.title)}</h3><p>${esc(x.text)}</p></li>`).join('')}</ul>`;
}

function aboutPage(ctx) {
  const t = copy[ctx.lang];
  const a = data[ctx.lang].about;
  return `${pageHero(ctx, { eyebrow: t.pages.about.eyebrow, title: t.pages.about.title, lead: t.tagline, trail: [[t.pages.about.title, ctx.path]] })}
<section class="section">
  <div class="container prose-split">
    <div class="prose">${a.intro.map((p, i) => `<p${i === 0 ? ' class="lead"' : ''}>${esc(p)}</p>`).join('')}</div>
    <dl class="pillars">${['vision', 'mission', 'values'].map((k) => `<div class="reveal"><dt>${esc(a[k].title)}</dt><dd>${esc(a[k].text)}</dd></div>`).join('')}</dl>
  </div>
</section>
<section class="section approach">
  <div class="container">
    <h2>${esc(t.home.whyTitle)}</h2>
    <ol class="why-list why-list--4">${t.home.why.map(([k, v], i) => `<li class="reveal"><span class="why-num">${pad(i + 1)}</span><h3>${esc(k)}</h3><p>${esc(v)}</p></li>`).join('')}</ol>
  </div>
</section>
<section class="section process">
  <div class="container"><div class="section-head"><div><p class="eyebrow">${esc(t.home.processEyebrow)}</p><h2>${esc(t.home.processTitle)}</h2></div></div>${processSteps(ctx)}</div>
</section>
${ctaBand(ctx, { form: false })}`;
}

function servicesPage(ctx) {
  const t = copy[ctx.lang];
  return `${pageHero(ctx, { eyebrow: t.nav.services, title: t.pages.services.title, lead: t.pages.services.lead, trail: [[t.nav.services, ctx.path]] })}
<section class="section"><div class="container">${serviceRows(ctx)}</div></section>
<section class="section process"><div class="container"><div class="section-head"><div><p class="eyebrow">${esc(t.home.processEyebrow)}</p><h2>${esc(t.home.processTitle)}</h2></div></div>${processSteps(ctx)}</div></section>
${ctaBand(ctx)}`;
}

function servicePage(ctx, i) {
  const t = copy[ctx.lang];
  const L = ctx.lang;
  const s = svc(L, i);
  const links = serviceLinks[s.slug];
  const faqs = faqList(L).filter((f) => links.faq.includes(f.i));
  const related = links.articles.map((k) => art(L, k));
  const others = allServices(L).filter((x) => x.slug !== s.slug);
  ctx.jsonld.push({
    '@context': 'https://schema.org', '@type': 'Service', '@id': `${SITE}/${ctx.path}#service`, name: s.title, description: s.intro.join(' '),
    serviceType: s.title, provider: { '@id': ORG_ID }, areaServed: { '@type': 'Country', name: 'United Arab Emirates' }, url: `${SITE}/${ctx.path}`, inLanguage: L,
  });
  const nextText = stripLabel(s.next.replace(/^«[^»]+»\s*—\s*/, ''));
  return `${pageHero(ctx, {
    eyebrow: t.nav.services, title: s.title, lead: s.intro.join(' '),
    trail: [[t.nav.services, `${L}/services/`], [s.title, ctx.path]],
    actions: `<div class="btn-row"><a class="btn btn-gold btn-lg" href="#enquire">${esc(t.service.nextCta)}${icon('arrow')}</a>${waButton(ctx)}</div>`,
    aside: `<div class="page-hero-icon" aria-hidden="true">${icon(s.icon)}<span>${pad(i + 1)}</span></div>`,
  })}
<section class="section">
  <div class="container service-layout">
    <div class="service-main">
      <h2>${esc(t.service.includes)}</h2>
      <ol class="includes">${s.includes.map((x) => `<li class="reveal">${icon('check')}<span>${esc(x)}</span></li>`).join('')}</ol>
      <div class="docs-panel reveal">
        <h2 class="h3">${icon('file')}${esc(t.service.documents)}</h2>
        <ul class="doc-chips">${s.documents.split(/[;؛،,]\s*(?:and\s+|و)?/).map((d) => d.replace(/\.$/, '').trim()).filter(Boolean).map((d) => d.charAt(0).toUpperCase() + d.slice(1)).map((d) => `<li>${esc(d)}</li>`).join('')}</ul>
        <p class="small muted">${esc(t.service.documentsNote)}</p>
      </div>
      ${s.slug === 'einvoicing' ? timeline(ctx) : ''}
    </div>
    <aside class="service-aside">
      <div class="next-panel">
        <h2 class="h3">${esc(t.service.nextTitle)}</h2>
        <p>${esc(nextText)}</p>
        <a class="btn btn-gold" href="#enquire">${esc(t.service.nextCta)}</a>
        ${waButton(ctx, 'btn btn-outline')}
      </div>
    </aside>
  </div>
</section>
${faqs.length ? `<section class="section faq-section"><div class="container faq-grid"><div><h2>${esc(t.service.relatedFaq)}</h2><a class="link-arrow" href="${ctx.href(`${L}/faq/`)}">${esc(t.home.allFaq)}${icon('arrow')}</a></div>${faqAccordion(ctx, faqs)}</div></section>` : ''}
<section class="section insights"><div class="container"><h2>${esc(t.service.related)}</h2>${articleCards(ctx, related)}</div></section>
<div id="enquire">${ctaBand(ctx, { preselect: s.slug })}</div>
<section class="section other-services"><div class="container"><h2 class="h3">${esc(t.service.other)}</h2><ul class="chip-links">${others.map((o) => `<li><a href="${ctx.href(`${L}/services/${o.slug}/`)}">${icon(o.icon)}${esc(o.title)}</a></li>`).join('')}</ul></div></section>`;
}

function industriesPage(ctx) {
  const t = copy[ctx.lang];
  return `${pageHero(ctx, { eyebrow: t.nav.services, title: t.pages.industries.title, lead: t.pages.industries.lead, trail: [[t.pages.industries.title, ctx.path]] })}
<section class="section"><div class="container">${industryGrid(ctx)}</div></section>
<section class="section services-section"><div class="container"><div class="section-head"><div><p class="eyebrow">${esc(t.home.servicesEyebrow)}</p><h2>${esc(t.home.servicesTitle)}</h2></div></div>${serviceRows(ctx)}</div></section>
${ctaBand(ctx)}`;
}

function insightsPage(ctx) {
  const t = copy[ctx.lang];
  const list = allArticles(ctx.lang);
  const cats = [...new Set(list.map((a) => a.category))];
  ctx.jsonld.push({ '@context': 'https://schema.org', '@type': 'ItemList', itemListElement: list.map((a, i) => ({ '@type': 'ListItem', position: i + 1, url: `${SITE}/${ctx.lang}/insights/${a.slug}/`, name: a.title })) });
  const all = ctx.lang === 'ar' ? 'الكل' : 'All';
  return `${pageHero(ctx, { eyebrow: t.home.insightsEyebrow, title: t.pages.insights.title, lead: t.pages.insights.lead, trail: [[t.pages.insights.title, ctx.path]] })}
<section class="section">
  <div class="container">
    <div class="filter" data-filter hidden role="group" aria-label="${ctx.lang === 'ar' ? 'تصفية حسب الموضوع' : 'Filter by topic'}">
      <button type="button" aria-pressed="true" data-filter-value="">${all}</button>
      ${cats.map((c) => `<button type="button" aria-pressed="false" data-filter-value="${esc(c)}">${esc(c)}</button>`).join('')}
    </div>
    ${articleCards(ctx, list)}
    <p class="filter-count sr-only" role="status" aria-live="polite" data-filter-status></p>
  </div>
</section>
${ctaBand(ctx, { form: false })}`;
}

function articlePage(ctx, i) {
  const t = copy[ctx.lang];
  const L = ctx.lang;
  const a = art(L, i);
  const date = fmtDate(cfg.reviewedDate, L);
  const svcSlug = articleService[i];
  const s = svc(L, serviceSlugs.indexOf(svcSlug));
  const secs = a.sections.map((x, k) => ({ ...x, id: `s${k + 1}` }));
  const more = allArticles(L).filter((x) => x.index !== i).slice(0, 3);
  const description = (secs[0]?.p[0] || a.title).slice(0, 158).replace(/\s+\S*$/, '') + '…';
  ctx.description = description;
  ctx.jsonld.push({
    '@context': 'https://schema.org', '@type': 'Article', '@id': `${SITE}/${ctx.path}#article`, headline: a.title, description,
    inLanguage: L, datePublished: cfg.reviewedDate, dateModified: cfg.reviewedDate, articleSection: a.category, keywords: a.keywords.join(', '),
    author: { '@id': ORG_ID }, publisher: { '@id': ORG_ID }, mainEntityOfPage: `${SITE}/${ctx.path}`, image: `${SITE}/assets/img/og-${L}.png`,
    citation: a.refs.map((r) => r.url), about: { '@type': 'Thing', name: a.category },
  });
  const bc = breadcrumbs(ctx, [[t.pages.insights.title, `${L}/insights/`], [a.title, ctx.path]]);
  ctx.jsonld.push(bc.ld);
  return `<article class="article">
  <header class="page-hero page-hero--article">
    <div class="container article-head">
      ${bc.html}
      <p class="eyebrow">${esc(a.category)}</p>
      <h1>${esc(a.title)}</h1>
      <p class="article-meta"><span>${esc(t.article.by)}: ${esc(t.article.author)}</span><span>${esc(t.reviewed)}: <time datetime="${cfg.reviewedDate}">${esc(date)}</time></span></p>
    </div>
    <svg class="hero-road-line" viewBox="0 0 1200 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 110 C 400 110, 700 90, 1200 10"/></svg>
  </header>
  <div class="container article-layout">
    <aside class="toc" aria-labelledby="toc-h">
      <h2 id="toc-h" class="toc-h">${esc(t.article.contents)}</h2>
      <ol>${secs.filter((x) => x.h).map((x) => `<li><a href="#${x.id}">${esc(x.h)}</a></li>`).join('')}</ol>
      <div class="toc-service"><p class="small muted">${esc(t.article.relatedService)}</p><a href="${ctx.href(`${L}/services/${s.slug}/`)}">${icon(s.icon)}${esc(s.title)}</a></div>
    </aside>
    <div class="article-body prose">
      ${secs.map((x) => `${x.h ? `<h2 id="${x.id}">${esc(x.h)}</h2>` : ''}${x.p.map((p) => `<p>${esc(p)}</p>`).join('')}`).join('\n')}
      ${i === 4 ? timeline(ctx) : ''}
      <aside class="article-cta">
        <p class="h3">${esc(stripLabel(a.cta))}</p>
        <div class="btn-row"><a class="btn btn-gold" href="${ctx.href(`${L}/book-consultation/`)}">${esc(t.article.ctaButton)}</a>${waButton(ctx)}</div>
      </aside>
      <section class="sources" aria-labelledby="src-h">
        <h2 id="src-h" class="h3">${esc(t.article.sources)}</h2>
        <ul>${a.refs.map((r) => `<li><a href="${esc(r.url)}" rel="noopener" target="_blank">${esc(r.name)}${icon('external', 'icon-sm')}</a></li>`).join('')}</ul>
        <p class="small muted">${esc(t.article.disclaimer)}</p>
      </section>
    </div>
  </div>
</article>
<section class="section insights"><div class="container"><h2>${esc(t.article.more)}</h2>${articleCards(ctx, more)}</div></section>`;
}

function faqPage(ctx) {
  const t = copy[ctx.lang];
  const list = faqList(ctx.lang);
  ctx.jsonld.push({ '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: list.map((f) => ({ '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } })) });
  return `${pageHero(ctx, { eyebrow: t.nav.faq, title: t.pages.faq.title, lead: t.pages.faq.lead, trail: [[t.pages.faq.title, ctx.path]] })}
<section class="section"><div class="container narrow">${faqAccordion(ctx, list)}</div></section>
${ctaBand(ctx)}`;
}

function bookPage(ctx) {
  const t = copy[ctx.lang];
  return `${pageHero(ctx, { eyebrow: t.brandShort, title: t.pages.book.title, lead: t.pages.book.lead, trail: [[t.pages.book.title, ctx.path]], actions: hasWa ? `<div class="btn-row">${waButton(ctx)}</div>` : '' })}
<section class="section">
  <div class="container form-layout">
    <div class="form-card">${enquiryForm(ctx)}</div>
    <aside class="form-aside">
      <h2 class="h3">${esc(t.pages.book.stepsTitle)}</h2>
      ${processSteps(ctx).replace('road-steps', 'road-steps road-steps--vertical')}
    </aside>
  </div>
</section>`;
}

function contactPage(ctx) {
  const t = copy[ctx.lang];
  const c = data[ctx.lang].contact;
  const k = t.contact;
  const row = (ic, label, value) => `<div><dt>${ic}${esc(label)}</dt><dd>${value}</dd></div>`;
  const rows = [
    row(icon('pin'), k.location, `${esc(t.location)}<span class="small muted d-block">${esc(k.locationNote)}</span>`),
    row(icon('instagram'), k.instagram, `<a href="https://www.instagram.com/${esc(cfg.instagram)}/" rel="noopener" target="_blank" dir="ltr"><bdi dir="ltr">@${esc(cfg.instagram)}</bdi></a>`),
    hasWa ? row(waIcon, k.whatsapp, `<a href="https://wa.me/${waDigits}" rel="noopener" target="_blank" dir="ltr">${waDisplay}</a>`) : (cfg.showPlaceholders ? row(waIcon, k.whatsapp, placeholder(ctx, k.whatsapp)) : ''),
    cfg.phone ? row(icon('phone'), k.phone, `<a href="tel:${esc(cfg.phone.replace(/\s/g, ''))}" dir="ltr">${esc(cfg.phone)}</a>`) : '',
    cfg.email ? row(icon('mail'), k.email, `<a href="mailto:${esc(cfg.email)}">${esc(cfg.email)}</a>`) : (cfg.showPlaceholders ? row(icon('mail'), k.email, placeholder(ctx, k.email)) : ''),
    cfg.hours[ctx.lang] ? row(icon('clock'), k.hours, esc(cfg.hours[ctx.lang])) : (cfg.showPlaceholders ? row(icon('clock'), k.hours, placeholder(ctx, k.hours)) : ''),
    cfg.licence ? row(icon('id'), k.licence, esc(cfg.licence)) : '',
  ].join('');
  return `${pageHero(ctx, { eyebrow: t.nav.contact, title: c.title || t.pages.contact.title, lead: c.intro, trail: [[t.pages.contact.title, ctx.path]], actions: hasWa ? `<div class="btn-row">${waButton(ctx, 'btn btn-gold btn-lg')}</div>` : '' })}
<section class="section">
  <div class="container form-layout">
    <div class="form-card">${enquiryForm(ctx)}</div>
    <aside class="form-aside"><h2 class="h3">${esc(k.detailsTitle)}</h2><dl class="contact-list">${rows}</dl></aside>
  </div>
</section>`;
}

function policyPage(ctx, which) {
  const t = copy[ctx.lang];
  const p = data[ctx.lang].policies;
  const contactLink = cfg.email ? cfg.email : (ctx.lang === 'ar' ? 'صفحة التواصل' : 'our Contact page');
  const paras = p[which].paras.map((x) => esc(x).replace(/\[(official email|البريد الرسمي)\]/, cfg.email ? esc(cfg.email) : `<a href="${ctx.href(`${ctx.lang}/contact/`)}">${esc(contactLink)}</a>`));
  return `${pageHero(ctx, { title: t.pages[which].title, trail: [[t.pages[which].title, ctx.path]] })}
<section class="section"><div class="container narrow prose">
  ${cfg.showPlaceholders ? `<p class="form-notice" role="note">${icon('file')}<span>${esc(p.draftNotice)}</span></p>` : ''}
  ${paras.map((x) => `<p>${x}</p>`).join('')}
</div></section>`;
}

// ---------- register ----------
addPage('home', '', homePage);
addPage('about', 'about/', aboutPage);
addPage('services', 'services/', servicesPage);
serviceSlugs.forEach((slug, i) => addPage(`service:${slug}`, `services/${slug}/`, (ctx) => servicePage(ctx, i), { seoKey: slug }));
addPage('industries', 'industries/', industriesPage);
addPage('insights', 'insights/', insightsPage);
articleSlugs.forEach((slug, i) => addPage(`article:${slug}`, `insights/${slug}/`, (ctx) => articlePage(ctx, i), { article: i, ogType: 'article' }));
addPage('faq', 'faq/', faqPage);
addPage('book', 'book-consultation/', bookPage);
addPage('contact', 'contact/', contactPage);
addPage('privacy', 'privacy/', (ctx) => policyPage(ctx, 'privacy'));
addPage('terms', 'terms/', (ctx) => policyPage(ctx, 'terms'));

// ---------- write ----------
function rmrf(p) { fs.rmSync(p, { recursive: true, force: true }); }
function copyDir(src, dst) {
  fs.mkdirSync(dst, { recursive: true });
  for (const e of fs.readdirSync(src, { withFileTypes: true })) {
    const s = path.join(src, e.name), d = path.join(dst, e.name);
    e.isDirectory() ? copyDir(s, d) : fs.copyFileSync(s, d);
  }
}
function write(rel, html) {
  const out = path.join(DIST, rel);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, html);
}

rmrf(DIST);
copyDir(path.join(ROOT, 'src/assets'), path.join(DIST, 'assets'));

for (const pg of pages) {
  const t = copy[pg.lang];
  const href = makeLinker(pg.path);
  const ctx = { ...pg, href, jsonld: [] };
  const seoKey = pg.meta.seoKey || pg.key;
  let [title, description] = t.seo[seoKey] || [];
  const body = pg.render(ctx);
  if (pg.meta.article !== undefined) { title = `${art(pg.lang, pg.meta.article).title} | ${t.brandShort}`; description = ctx.description; }
  ctx.jsonld.unshift(webPageLd(ctx, title, description, pg.key === 'faq' ? 'WebPage' : pg.meta.article !== undefined ? 'WebPage' : pg.key === 'contact' ? 'ContactPage' : pg.key === 'about' ? 'AboutPage' : 'WebPage'));
  if (pg.key !== 'home') ctx.jsonld.push(orgLd());
  write(`${pg.path}index.html`, layout({ ...ctx, title, description, ogType: pg.meta.ogType }, body));
}

// Root: language entry point (Arabic is the default/source edition).
write('index.html', `<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(copy.ar.brand)} | ${esc(copy.en.brand)}</title>
<meta name="description" content="${esc(copy.ar.seo.home[1])}">
<link rel="canonical" href="${SITE}/${cfg.defaultLang}/">
<link rel="alternate" hreflang="ar" href="${SITE}/ar/"><link rel="alternate" hreflang="en" href="${SITE}/en/"><link rel="alternate" hreflang="x-default" href="${SITE}/${cfg.defaultLang}/">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/css/site.css?v=${BUILD_ID}">
<script>
(function(){try{var s=localStorage.getItem('ro-lang');var l=s||((navigator.language||'').toLowerCase().indexOf('ar')===0?'ar':(navigator.language?'en':'${cfg.defaultLang}'));location.replace((l==='en'?'en':'ar')+'/');}catch(e){location.replace('${cfg.defaultLang}/');}})();
</script>
<noscript><meta http-equiv="refresh" content="0; url=${cfg.defaultLang}/"></noscript>
</head>
<body class="lang-gate">
<main class="lang-gate-inner">
  ${MARK}
  <p class="lang-gate-name">${esc(copy.ar.brand)}<br><span lang="en">${esc(copy.en.brand)}</span></p>
  <p class="btn-row"><a class="btn btn-gold" href="ar/" hreflang="ar">العربية</a><a class="btn btn-outline" href="en/" hreflang="en" lang="en">English</a></p>
</main>
</body>
</html>`);

// 404 (bilingual; served by most static hosts at any depth, so links are absolute).
write('404.html', `<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>${esc(copy.ar.pages.notFound.title)} | ${esc(copy.en.pages.notFound.title)}</title><link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/css/site.css?v=${BUILD_ID}"></head>
<body class="lang-gate"><main class="lang-gate-inner">${MARK}
<h1 class="h2">${esc(copy.ar.pages.notFound.title)}</h1><p>${esc(copy.ar.pages.notFound.text)}</p>
<p lang="en" dir="ltr">${esc(copy.en.pages.notFound.title)}. ${esc(copy.en.pages.notFound.text)}</p>
<p class="btn-row"><a class="btn btn-gold" href="/ar/">${esc(copy.ar.pages.notFound.back)}</a><a class="btn btn-outline" href="/en/" lang="en">${esc(copy.en.pages.notFound.back)}</a></p>
</main></body></html>`);

// sitemap.xml with hreflang alternates
const uniqueRels = [...new Set(pages.map((p) => p.rel))];
write('sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
${uniqueRels.flatMap((rel) => LANGS.map((l) => `  <url>
    <loc>${SITE}/${l}/${rel}</loc>
    <lastmod>${cfg.reviewedDate}</lastmod>
    <xhtml:link rel="alternate" hreflang="ar" href="${SITE}/ar/${rel}"/>
    <xhtml:link rel="alternate" hreflang="en" href="${SITE}/en/${rel}"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="${SITE}/${cfg.defaultLang}/${rel}"/>
  </url>`)).join('\n')}
</urlset>
`);

// robots.txt — search engines and AI answer engines are allowed by default.
write('robots.txt', `# Road One Tax Consultancy
# All crawlers, including search engines and AI answer engines, may index public pages.
User-agent: *
Allow: /

# Named AI crawlers (explicitly allowed; change here if the business decides otherwise)
User-agent: GPTBot
User-agent: OAI-SearchBot
User-agent: ChatGPT-User
User-agent: PerplexityBot
User-agent: ClaudeBot
User-agent: Claude-SearchBot
User-agent: Google-Extended
User-agent: Applebot-Extended
User-agent: Bingbot
Allow: /

Sitemap: ${SITE}/sitemap.xml
`);

// llms.txt — a plain summary of the entity and its key pages for AI systems.
const en = copy.en;
write('llms.txt', `# ${en.brand} (${copy.ar.brand})

> ${en.footer.about} Based in ${en.location}. Website available in Arabic (/ar/) and English (/en/).

Road One is a private tax advisory firm. It is not a government authority and does not claim to be an accredited e-invoicing service provider. Content on the site is general educational information reviewed on ${fmtDate(cfg.reviewedDate, 'en')}, not individual tax advice.

## Services
${allServices('en').map((s) => `- [${s.title}](${SITE}/en/services/${s.slug}/): ${s.summary}`).join('\n')}

## Guides
${allArticles('en').map((a) => `- [${a.title}](${SITE}/en/insights/${a.slug}/): ${a.category}`).join('\n')}

## Company
- [About](${SITE}/en/about/)
- [Industries served](${SITE}/en/industries/)
- [FAQs](${SITE}/en/faq/)
- [Book a consultation](${SITE}/en/book-consultation/)
- [Contact](${SITE}/en/contact/)

## Arabic edition
- [الرئيسية](${SITE}/ar/)
${allServices('ar').map((s) => `- [${s.title}](${SITE}/ar/services/${s.slug}/)`).join('\n')}
`);

console.log(`Built ${pages.length} pages (+ root, 404, sitemap, robots, llms.txt) into dist/ — WhatsApp ${hasWa ? 'on' : 'off'}, form endpoint ${cfg.formEndpoint ? 'on' : 'off'}`);
