// Rend les gabarits de _fabrique/ en PDF et en PNG dans media/ressources/ (Playwright).
// Usage : NODE_PATH=<dossier node_modules avec playwright> node _sources/rendu.mjs . [dossier de copie des carrousels]
import { createRequire } from 'module';
import fs from 'fs'; import path from 'path';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PW || 'playwright');
const R = path.resolve(process.argv[2] || '.'), copie = process.argv[3];
const travaux = JSON.parse(fs.readFileSync(R + '/_fabrique/travaux.json')).filter(t => !process.env.SEUL || t.out.includes(process.env.SEUL)); // SEUL=guide-ia : un seul document
const sortie = R + '/media/ressources/';
const b = await chromium.launch();
for (const t of travaux) {
  const p = await b.newPage({ viewport: { width: t.w || 794, height: t.h || 1123 }, deviceScaleFactor: t.echelle || 1 });
  await p.goto('file://' + R + '/_fabrique/' + t.html + '.html');
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(250);
  if (t.type === 'pdf') await p.pdf({ path: sortie + t.out, format: 'A4', printBackground: true, margin: t.marges || { top: 0, right: 0, bottom: 0, left: 0 } });
  else if (t.type === 'png' || t.type === 'jpg') await p.screenshot({ path: sortie + t.out, clip: { x: 0, y: 0, width: t.w, height: t.h }, ...(t.type === 'jpg' ? { type: 'jpeg', quality: 88 } : {}) });
  else {
    const els = await p.$$(t.selecteur);
    for (let i = 0; i < els.length; i++) {
      const nom = t.out.replace('{n}', i + 1);
      await els[i].screenshot({ path: sortie + nom });
      if (copie && t.copie) { fs.mkdirSync(copie, { recursive: true }); fs.copyFileSync(sortie + nom, path.join(copie, nom)); }
    }
  }
  const debord = await p.evaluate(() => [...document.querySelectorAll('.feuille,.d,.c,.p')].filter(e => e.scrollHeight > e.clientHeight + 1).length);
  console.log(t.out, debord ? '⚠ déborde (' + debord + ')' : 'ok');
  await p.close();
}
await b.close();
