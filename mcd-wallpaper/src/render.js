const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [svgFile, out, w, h] = process.argv.slice(2);
  const svg = fs.readFileSync(svgFile, 'utf8');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  await p.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: out, omitBackground: true });
  await b.close();
})();
