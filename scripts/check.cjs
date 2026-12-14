// QA crawl: `npm run serve` in one terminal, then `npm run check`.
// Checks every page in sitemap.xml (both languages): HTTP 200, internal links and assets
// resolve, one <h1>, lang/dir set, title + description + canonical + hreflang present,
// JSON-LD parses, no console errors, no horizontal overflow at 375px.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE = process.env.BASE || 'http://localhost:4321';
const SITE = JSON.parse(fs.readFileSync(path.join(__dirname, '../config/site.json'), 'utf8')).siteUrl.replace(/\/$/, '');

(async () => {
  const sitemap = await (await fetch(BASE + '/sitemap.xml')).text();
  const urls = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1].replace(SITE, BASE));
  const browser = await chromium.launch();
  const problems = [];
  const checked = new Map();
  const status = async (u) => {
    if (!checked.has(u)) checked.set(u, fetch(u, { redirect: 'follow' }).then((r) => r.status).catch(() => 0));
    return checked.get(u);
  };

  for (const url of urls) {
    for (const width of [1440, 375]) {
      const page = await browser.newPage({ viewport: { width, height: 900 } });
      const errors = [];
      page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
      page.on('pageerror', (e) => errors.push(String(e)));
      const res = await page.goto(url, { waitUntil: 'networkidle' });
      const p = (msg) => problems.push(`${url.replace(BASE, '')} @${width}: ${msg}`);
      if (!res || res.status() !== 200) p(`HTTP ${res && res.status()}`);
      if (errors.length) p(`console: ${errors.join(' | ')}`);
      const info = await page.evaluate(() => ({
        h1: document.querySelectorAll('h1').length,
        lang: document.documentElement.lang, dir: document.documentElement.dir,
        title: document.title, desc: document.querySelector('meta[name=description]')?.content,
        canonical: document.querySelector('link[rel=canonical]')?.href,
        hreflang: document.querySelectorAll('link[rel=alternate][hreflang]').length,
        ld: [...document.querySelectorAll('script[type="application/ld+json"]')].map((s) => { try { JSON.parse(s.textContent); return true; } catch { return false; } }),
        overflow: document.documentElement.scrollWidth - window.innerWidth,
        links: [...document.querySelectorAll('a[href]')].map((a) => a.href),
        assets: [...document.querySelectorAll('link[href], script[src], img[src]')].map((e) => e.href || e.src),
        ids: [...document.querySelectorAll('a[href^="#"]')].map((a) => a.getAttribute('href').slice(1)).filter((id) => id && !document.getElementById(id)),
        unlabeled: [...document.querySelectorAll('input, select, textarea')].filter((el) => el.type !== 'hidden' && !(el.labels && el.labels.length) && !el.getAttribute('aria-label')).length,
        imgNoAlt: [...document.querySelectorAll('img:not([alt])')].length,
      }));
      if (width === 1440) {
        if (info.h1 !== 1) p(`${info.h1} h1 elements`);
        if (!info.lang || !info.dir) p('missing lang/dir');
        if (!info.title || !info.desc) p('missing title/description');
        if (!info.canonical) p('missing canonical');
        if (info.hreflang < 3) p('missing hreflang');
        if (info.ld.includes(false)) p('invalid JSON-LD');
        if (info.ids.length) p(`broken in-page anchors: ${info.ids.join(', ')}`);
        if (info.unlabeled) p(`${info.unlabeled} form controls without labels`);
        if (info.imgNoAlt) p(`${info.imgNoAlt} images without alt`);
        for (const l of [...info.links, ...info.assets]) {
          if (!l.startsWith(BASE) && !l.startsWith(SITE)) continue;
          const u = l.replace(SITE, BASE).split('#')[0];
          if (!u.startsWith(BASE)) continue;
          const s = await status(u);
          if (s !== 200) p(`link ${u.replace(BASE, '')} → ${s}`);
        }
      }
      if (info.overflow > 1) p(`horizontal overflow ${info.overflow}px`);
      await page.close();
    }
  }
  await browser.close();
  console.log(`Checked ${urls.length} pages at 1440px and 375px, ${checked.size} unique internal URLs.`);
  if (problems.length) { console.log(problems.join('\n')); process.exitCode = 1; } else console.log('No problems found.');
})();
