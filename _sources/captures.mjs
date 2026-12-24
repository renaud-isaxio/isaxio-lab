// Captures de contrôle (mobile 375 et ordinateur 1280) + vérifications : débordement, liens internes, ancres, noindex.
// Usage : PW=<chemin de playwright> node _sources/captures.mjs http://127.0.0.1:4391 _captures page1 page2 ...
import { createRequire } from 'module'; import fs from 'fs';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PW || 'playwright');
const [,, base, dossier, ...pages] = process.argv;
fs.mkdirSync(dossier, { recursive: true });
const b = await chromium.launch();
const plan = await (await fetch(base + '/sitemap.xml')).text().then(t => [...t.matchAll(/<loc>(.*?)<\/loc>/g)].map(m => m[1]));
const vus = new Map(); let soucis = 0;
for (const [nom, w, h] of [['mobile', 375, 800], ['ordinateur', 1280, 900]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, reducedMotion: 'reduce', deviceScaleFactor: 1 });
  await ctx.route(/umami\.is/, r => r.fulfill({ status: 200, contentType: 'text/javascript', body: '' })); // pas de mesure d'audience pendant les essais
  for (const pg of pages) {
    const p = await ctx.newPage(); const err = [];
    p.on('console', m => { if (m.type() === 'error') err.push(m.text()); }); p.on('pageerror', e => err.push(String(e)));
    p.on('response', r => { if (r.status() >= 400 && r.url().startsWith(base)) err.push(r.status() + ' ' + r.url()); });
    await p.goto(base + pg, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    const info = await p.evaluate(() => ({
      deborde: document.documentElement.scrollWidth - innerWidth,
      robots: (document.querySelector('meta[name=robots]') || {}).content,
      h1: document.querySelectorAll('h1').length,
      sansAlt: [...document.querySelectorAll('img')].filter(i => !i.hasAttribute('alt')).length,
      liens: [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href')),
      ids: [...document.querySelectorAll('[id]')].map(e => e.id),
    }));
    vus.set(pg, info);
    const nomf = (pg.replace(/\//g, '') || 'accueil') + '-' + nom + '.png';
    await p.screenshot({ path: dossier + '/' + nomf, fullPage: true });
    const pb = [];
    if (info.deborde > 0) pb.push('déborde de ' + info.deborde + ' px');
    const attendu = plan.includes('https://lab.isaxio.com' + pg) ? 'index,follow' : 'noindex,nofollow';
    if (info.robots !== attendu) pb.push('robots = ' + info.robots + ', attendu ' + attendu);
    if (info.h1 !== 1) pb.push(info.h1 + ' h1');
    if (info.sansAlt) pb.push(info.sansAlt + ' image(s) sans alt');
    if (err.length) pb.push(...err);
    if (pb.length) soucis++;
    console.log(nom.padEnd(10), pg.padEnd(22), pb.length ? '⚠ ' + pb.join(' | ') : 'ok');
    await p.close();
  }
  await ctx.close();
}
// liens internes et ancres
const ctx = await b.newContext(); const p = await ctx.newPage();
const cache = new Map();
async function ids(u) { if (!cache.has(u)) { const r = await p.goto(u).catch(() => null); cache.set(u, r && r.status() < 400 ? await p.evaluate(() => [...document.querySelectorAll('[id]')].map(e => e.id)) : null); } return cache.get(u); }
for (const [pg, info] of vus) for (const h of new Set(info.liens)) {
  if (/^(https?:|mailto:|tel:)/.test(h)) continue;
  const u = new URL(h, base + pg); const cible = u.origin + u.pathname;
  const l = /\.(pdf|png|jpg|webp|html|xml)$/.test(u.pathname) ? ((await ctx.request.get(cible)).status() < 400 ? [] : null) : await ids(cible);
  if (l === null) { console.log('⚠ lien cassé', pg, '→', h); soucis++; }
  else if (u.hash && !l.includes(decodeURIComponent(u.hash.slice(1)))) { console.log('⚠ ancre absente', pg, '→', h); soucis++; }
}
console.log(soucis ? soucis + ' souci(s)' : 'liens internes et ancres : ok');
await b.close();
