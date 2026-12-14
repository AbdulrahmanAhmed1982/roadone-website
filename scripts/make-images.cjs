// Generates favicon, apple-touch icon, logo PNG and Open Graph images from the official mark
// (src/assets/img/mark.svg, traced from content/source/road-one-logo-official.jpg).
// Needs Playwright (pre-installed in this environment): `node scripts/make-images.cjs`
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const IMG = path.join(ROOT, 'src/assets/img');
const mark = fs.readFileSync(path.join(IMG, 'mark.svg'), 'utf8');
const fontCss = ['arabic', 'latin'].flatMap((s) => [400, 600, 700].map((w) => `@font-face{font-family:Plex;font-weight:${w};src:url(file://${ROOT}/src/assets/fonts/plex-${s}-${w}.woff2) format('woff2');}`)).join('');

const GRAD = '<defs><linearGradient id="g" x1="0.3" y1="0" x2="0.62" y2="1"><stop offset="0" stop-color="#001C54"/><stop offset=".5" stop-color="#0A4FA6"/><stop offset="1" stop-color="#00B2F3"/></linearGradient></defs>';
const markGrad = mark.replace('fill="currentColor"', 'fill="url(#g)"').replace('aria-hidden="true">', `aria-hidden="true">${GRAD}`);
const [, , VW, VH] = mark.match(/viewBox="([^"]+)"/)[1].split(/\s+/).map(Number);

(async () => {
  // favicon.svg: official gradient mark on a white rounded tile, readable at 16px
  const k = 50 / VH;
  const fav = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">${GRAD}<rect width="64" height="64" rx="12" fill="#FFFFFF"/><g transform="translate(${(64 - VW * k) / 2} 7) scale(${k})" fill="url(#g)">${mark.replace(/^<svg[^>]*>/, '').replace('</svg>', '').replace(/ fill="currentColor"/, '')}</g></svg>`;
  fs.writeFileSync(path.join(IMG, 'favicon.svg'), fav);

  const browser = await chromium.launch();
  const page = await browser.newPage();
  const shot = async (html, w, h, out, transparent = false) => {
    await page.setViewportSize({ width: w, height: h });
    await page.setContent(`<!doctype html><html><head><style>${fontCss}html,body{margin:0;width:${w}px;height:${h}px;overflow:hidden;font-family:Plex,sans-serif}</style></head><body>${html}</body></html>`, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(IMG, out), omitBackground: transparent });
  };

  await shot(`<img src="data:image/svg+xml;base64,${Buffer.from(fav).toString('base64')}" width="32" height="32">`, 32, 32, 'favicon-32.png');
  await shot(`<div style="width:180px;height:180px;background:#fff;display:grid;place-items:center"><div style="width:120px">${markGrad}</div></div>`, 180, 180, 'apple-touch-icon.png');
  // logo.png: the official full lockup (mark + Arabic + English), trimmed, for structured data.
  const official = fs.readFileSync(path.join(ROOT, 'content/source/road-one-logo-official.jpg')).toString('base64');
  await shot(`<div style="width:1280px;height:820px;overflow:hidden;background:#fff"><img src="data:image/jpeg;base64,${official}" style="display:block;width:1536px;margin:-20px 0 0 -128px"></div>`, 1280, 820, 'logo.png');

  for (const lang of ['ar', 'en']) {
    const rtl = lang === 'ar';
    const name = rtl ? 'روود ون للإستشارات الضريبية' : 'Road One Tax Consultancy';
    const alt = rtl ? 'Road One Tax Consultancy' : 'روود ون للإستشارات الضريبية';
    const tag = rtl ? 'طريق أوضح لالتزام ضريبي أفضل' : 'A Clearer Path to Better Tax Compliance.';
    const sub = rtl ? 'ضريبة الشركات · القيمة المضافة · الفوترة الإلكترونية · الامتثال — الإمارات' : 'Corporate Tax · VAT · E-invoicing · Compliance — UAE';
    await shot(`<div dir="${rtl ? 'rtl' : 'ltr'}" style="position:relative;width:1200px;height:630px;background:linear-gradient(160deg,#102C54,#0C2344);color:#F8F7F4;display:flex;align-items:center;gap:56px;padding:0 88px;box-sizing:border-box;overflow:hidden">
      <svg viewBox="0 0 1200 630" style="position:absolute;inset:0;${rtl ? 'transform:scaleX(-1)' : ''}"><path d="M780 630 C 900 470, 1010 260, 1120 0 L 1170 0 C 1080 260, 1000 470, 940 630Z" fill="rgba(255,255,255,.07)"/><path d="M860 630 C 970 470, 1060 260, 1145 0" fill="none" stroke="#C5A466" stroke-width="6" stroke-dasharray="22 18"/></svg>
      <div style="width:190px;flex:none;color:#fff;position:relative">${mark}</div>
      <div style="position:relative;max-width:760px">
        <div style="font-size:${rtl ? 60 : 58}px;font-weight:700;line-height:1.2">${name}</div>
        <div style="font-size:26px;font-weight:600;color:#DCC79A;margin-top:10px;${rtl ? '' : 'letter-spacing:.04em'}">${alt}</div>
        <div style="height:3px;width:120px;background:#C5A466;margin:34px 0"></div>
        <div style="font-size:34px;font-weight:600">${tag}</div>
        <div style="font-size:24px;color:#B9C3D3;margin-top:14px">${sub}</div>
      </div></div>`, 1200, 630, `og-${lang}.png`);
  }
  await browser.close();
  console.log('Images written to src/assets/img');
})();
