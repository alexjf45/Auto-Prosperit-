// Gera os PNGs 1080x1350 de um post a partir do JSON de conteúdo.
// Uso: node automacao/render.js automacao/posts/AAAA-MM-DD/post.json
// Saída: slide-01.png, slide-02.png... na mesma pasta do JSON.
// Sai com código 2 se algum texto não couber no slide (encurte o texto e rode de novo).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const jsonPath = path.resolve(process.argv[2] || '');
  if (!fs.existsSync(jsonPath)) { console.error('JSON não encontrado: ' + jsonPath); process.exit(1); }
  const post = JSON.parse(fs.readFileSync(jsonPath, 'utf8'));
  const n = post.slides.length;
  if (n < 2 || n > 10) { console.error('O carrossel precisa ter de 2 a 10 slides.'); process.exit(1); }

  const outDir = path.dirname(jsonPath);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 1500 }, deviceScaleFactor: 1 });
  const errors = [];
  p.on('pageerror', e => errors.push(e.message));
  await p.addInitScript(data => { window.POST = data; }, post);
  await p.goto('file://' + path.join(__dirname, 'template.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  if (errors.length) { console.error('Erro no template: ' + errors.join('; ')); await b.close(); process.exit(1); }
  const over = await p.evaluate(() => window.fitAll());

  for (const f of fs.readdirSync(outDir)) if (/^slide-\d+\.png$/.test(f)) fs.unlinkSync(path.join(outDir, f));
  for (let i = 1; i <= n; i++) {
    await p.locator('#s' + i).screenshot({ path: path.join(outDir, `slide-${String(i).padStart(2, '0')}.png`) });
  }
  await b.close();
  console.log(`${n} slides gerados em ${outDir}`);
  if (over.length) { console.error('Texto não coube em: ' + over.join(', ') + '. Encurte esses slides.'); process.exit(2); }
})();
