// Render build/pdf/profile-{lang}.html to assets/docs/road-one-company-profile-{lang}.pdf (Playwright/Chromium).
const { chromium } = require('playwright');
const path = require('path'); const fs = require('fs');
(async () => {
  const root = path.resolve(__dirname, '..');
  fs.mkdirSync(path.join(root, 'assets/docs'), { recursive: true });
  const b = await chromium.launch();
  for (const lang of ['ar', 'en', 'fr', 'es', 'de', 'zh', 'ru', 'hi', 'ur']) {
    const p = await b.newPage();
    await p.goto('file://' + path.join(root, 'build/pdf/profile-' + lang + '.html'), { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
    await p.pdf({ path: path.join(root, 'assets/docs/road-one-company-profile-' + lang + '.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true });
    await p.close();
  }
  await b.close(); console.log('pdf ok');
})();
