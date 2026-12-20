// Test du quiz : 4 parcours (tout I, C, D, A), égalité tranchée par la question 1, couloirs, clavier.
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PW || 'playwright');
const base = process.argv[2], dossier = process.argv[3];
const b = await chromium.launch(); let ko = 0;
const dis = (ok, t) => { if (!ok) ko++; console.log(ok ? 'ok ' : '⚠ KO', t); };
async function joue(p, rep, clavier) {
  await p.goto(base + '/quiz/'); await p.click('#q-go');
  for (let q = 0; q < 8; q++) {
    if (clavier) { for (let i = 0; i < rep[q]; i++) await p.keyboard.press('ArrowDown'); if (rep[q] === 0) await p.keyboard.press('Space'); await p.keyboard.press('Enter'); }
    else await p.click(`#q-rep label:nth-child(${rep[q] + 1})`);
    if (q < 7) await p.waitForFunction(n => document.getElementById('q-num').textContent.startsWith('Question ' + n), q + 2);
  }
  await p.waitForSelector('#q-res:not([hidden])');
  return p.evaluate(() => ({ nom: document.getElementById('r-nom').textContent, profil: document.getElementById('q-res').dataset.profil,
    offre: document.querySelector('#r-offre h3')?.textContent, second: document.getElementById('r-second').hidden ? null : document.querySelector('#r-offre2 h3')?.textContent,
    acc: document.querySelector('#r-offre .acc')?.textContent, img: document.getElementById('r-img').getAttribute('src'), prix: document.getElementById('q-res').innerText.match(/\d+\s?€/g) }));
}
const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, reducedMotion: 'reduce' }); const p = await ctx.newPage();
// la mesure d'audience est interceptée : rien ne part vraiment pendant le test
await ctx.route(/umami\.is\/api/, r => r.fulfill({ status: 200, body: '{}' }));
const att = { 0: ['inquiet', 'La séance individuelle', 'Le cours du mercredi midi'], 1: ['curieux', 'Le cours du mercredi midi', null], 2: ['deborde', 'Le cours du mercredi midi', null], 3: ['accro', 'La séance individuelle', null] };
for (const k of [0, 1, 2, 3]) { const r = await joue(p, [k, k, k, k, k, k, k, 0]); dis(r.profil === att[k][0] && r.offre === att[k][1] && r.second === att[k][2], `tout ${'ICDA'[k]}, pour toi → ${r.nom} · ${r.offre}${r.second ? ' + ' + r.second : ''} · « ${r.acc || ''} » · prix visibles : ${r.prix}`); }
let r = await joue(p, [0, 0, 0, 0, 0, 0, 0, 2]); dis(r.offre === 'Le scan IA de ta journée', 'tout I, entreprise → ' + r.offre);
r = await joue(p, [3, 3, 3, 3, 3, 3, 3, 2]); dis(r.offre === 'Le parcours dirigeant' && r.second === "L'atelier d'équipe", 'tout A, entreprise → ' + r.offre + ' + ' + r.second);
r = await joue(p, [3, 3, 3, 3, 3, 3, 3, 3]); dis(r.offre === "L'atelier d'équipe" && r.second === 'Le parcours dirigeant', 'tout A, équipe → ' + r.offre + ' + ' + r.second);
r = await joue(p, [1, 0, 0, 0, 1, 1, 2, 0]); dis(r.profil === 'curieux', 'égalité I 3, C 3, question 1 = C → ' + r.nom);
r = await joue(p, [0, 1, 1, 1, 0, 0, 2, 0]); dis(r.profil === 'inquiet', 'égalité I 3, C 3, question 1 = I → ' + r.nom);
r = await joue(p, [2, 0, 0, 0, 1, 1, 1, 0]); dis(r.profil === 'inquiet', 'égalité I 3, C 3, question 1 = D (hors égalité) → ' + r.nom + ' (premier profil à égalité rencontré)');
r = await joue(p, [1, 1, 1, 1, 1, 1, 1, 1], true); dis(r.profil === 'curieux', 'au clavier seulement (flèches, Entrée) → ' + r.nom);
// retour arrière
await p.goto(base + '/quiz/'); await p.click('#q-go'); await p.click('#q-rep label:nth-child(2)'); await p.waitForFunction(() => document.getElementById('q-num').textContent.startsWith('Question 2'));
await p.click('#q-retour'); dis(await p.evaluate(() => document.getElementById('q-num').textContent.startsWith('Question 1') && document.querySelector('#q-rep input:checked').value === '1'), 'bouton Retour : revient à la question 1, réponse gardée');
const envois = []; p.on('request', q => { if (q.method() !== 'GET') { const c = q.postData() || ''; if (!/umami/.test(q.url()) || /"data":\{[^}]|inquiet|curieux|deborde|accro/.test(c)) envois.push(q.url() + ' ' + c.slice(0, 600)); else console.log('    (mesure Umami sans réponse du quiz : ' + (JSON.parse(c).payload?.name || 'page vue') + ')'); } });
r = await joue(p, [0, 0, 0, 0, 0, 0, 0, 0]); dis(envois.length === 0, 'aucune réponse envoyée hors du navigateur ' + envois.join(' | '));
await p.screenshot({ path: dossier + '/quiz-resultat-ordinateur.png', fullPage: true });
const m = await (await b.newContext({ viewport: { width: 375, height: 800 }, reducedMotion: 'reduce' })).newPage();
await m.goto(base + '/quiz/'); await m.click('#q-go'); await m.screenshot({ path: dossier + '/quiz-question-mobile.png', fullPage: true });
await joue(m, [3, 3, 3, 3, 3, 3, 3, 2]); await m.screenshot({ path: dossier + '/quiz-resultat-mobile.png', fullPage: true });
dis(await m.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'résultat mobile sans débordement');
console.log(ko ? ko + ' échec(s)' : 'quiz : tout est bon'); await b.close();
