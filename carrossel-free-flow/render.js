// Gera os PNGs 1080x1350 do carrossel: node render.js
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 1500 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(__dirname, 'carrossel.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);
  for (let i = 1; i <= 8; i++) {
    await p.locator('#s' + i).screenshot({ path: path.join(__dirname, 'slides', `slide-${String(i).padStart(2, '0')}.png`) });
  }
  await b.close();
})();
