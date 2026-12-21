// Audit d'accessibilité avec axe-core (WCAG 2.1 A et AA). Usage : PW=<playwright> AXE=<axe.min.js> node _sources/accessibilite.mjs http://127.0.0.1:4391 / /gratuit/ ...
import { createRequire } from 'module'; import fs from 'fs';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PW || 'playwright');
const axe = fs.readFileSync(process.env.AXE, 'utf8');
const [,, base, ...pages] = process.argv;
const b = await chromium.launch(); let total = 0;
async function audit(p, nom) {
  await p.evaluate(() => document.fonts.ready); await p.addScriptTag({ content: axe });
  const r = await p.evaluate(() => axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'best-practice'] }));
  for (const v of r.violations) { total += v.nodes.length; console.log('⚠', nom, '·', v.id, '(' + v.impact + ')', v.nodes.length, 'élément(s) ·', v.nodes.slice(0, 12).map(n => n.target.join(' ') + (n.any[0]?.data?.contrastRatio ? ' [' + n.any[0].data.contrastRatio + ':1 ' + n.any[0].data.fgColor + ' sur ' + n.any[0].data.bgColor + ']' : '')).join(' | ')); }
  if (!r.violations.length) console.log('ok ', nom);
}
for (const [n, w] of [['mobile', 375], ['ordinateur', 1280]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: 900 }, reducedMotion: 'reduce' });
  await ctx.route(/umami\.is/, r => r.fulfill({ status: 200, contentType: 'text/javascript', body: '' }));
  for (const pg of pages) {
    const p = await ctx.newPage(); await p.goto(base + pg, { waitUntil: 'networkidle' }); await audit(p, n + ' ' + pg);
    if (pg === '/quiz/') {
      await p.click('#q-go'); await audit(p, n + ' /quiz/ (question)');
      for (let q = 0; q < 8; q++) { await p.click('#q-rep label:nth-child(1)'); if (q < 7) await p.waitForFunction(k => document.getElementById('q-num').textContent.startsWith('Question ' + k), q + 2); }
      await p.waitForSelector('#q-res:not([hidden])'); await audit(p, n + ' /quiz/ (résultat)');
    }
    if (pg === '/') { await p.focus('#c1'); await p.keyboard.press('ArrowRight'); await p.waitForTimeout(700); await audit(p, n + ' / (onglet entreprise)'); }
    await p.close();
  }
}
console.log(total ? total + ' élément(s) à corriger' : 'accessibilité : aucune violation'); await b.close();
