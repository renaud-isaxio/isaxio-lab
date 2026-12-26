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
  await p.waitForSelector('#q-res:not([hidden]), #q-porte:not([hidden])');
  if (await p.isVisible('#q-porte')) {   // le résultat se débloque contre un prénom et un email (brief refonte)
    PORTES.push(await p.evaluate(() => document.getElementById('q-res').hidden));
    await p.fill('#f-quiz-p', 'Test'); await p.fill('#f-quiz-e', 'test@example.com'); await p.check('#f-quiz-n');
    await p.click('#f-quiz button[type=submit]');
    await p.waitForSelector('#q-res:not([hidden])');
  }
  return p.evaluate(() => ({ nom: document.getElementById('r-nom').textContent, profil: document.getElementById('q-res').dataset.profil,
    offre: document.querySelector('#r-offre .nom-o')?.textContent.replace(/\u00a0/g, ' '), cartes: document.querySelectorAll('#q-res .carte').length, toutes: !!document.querySelector('.r-toutes a[href$="#formules"]'), rouges: document.querySelectorAll('#q-res .btn.rouge').length, reflexe: document.getElementById('r-reflexe').textContent,
    kit: document.querySelector('#r-kit a')?.getAttribute('href') || '', acc: document.querySelector('#r-offre .acc')?.textContent, img: document.getElementById('r-img').getAttribute('src'), prix: document.getElementById('q-res').innerText.match(/\d+\s?€/g) }));
}
const PORTES = [], FORMS = [];
const faux = r => { FORMS.push(r.request().postDataJSON()); r.fulfill({ status: 200, contentType: 'application/json', headers: { 'Access-Control-Allow-Origin': '*' }, body: '{"ok":true}' }); };
const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, reducedMotion: 'reduce' }); const p = await ctx.newPage();
await ctx.route(/workers\.dev/, faux);   // la fonction serveur est simulée : aucun contact créé pendant le test
// la mesure d'audience est interceptée : rien ne part vraiment pendant le test
await ctx.route(/umami\.is\/api/, r => r.fulfill({ status: 200, body: '{}' }));
// une seule offre recommandée sur les 8 combinaisons profil × couloir (brief du 22/12/2026, §2.3), lien « Voir toutes les formules », un seul bouton principal
const att = { toi: ['Le coaching individuel', 'Le cours du mercredi midi', 'Le cours du mercredi midi', 'Le programme « Prends l\'IA en main »'],
              entreprise: ['Le scan IA de ta journée', 'Le scan IA de ta journée', 'Le scan IA de ta journée', 'Le parcours dirigeant'] };
for (const [c, i8] of [['toi', 0], ['entreprise', 2], ['equipe', 3]]) for (const k of [0, 1, 2, 3]) {
  const r = await joue(p, [k, k, k, k, k, k, k, i8]); const voulu = att[c === 'toi' ? 'toi' : 'entreprise'][k];
  dis(r.profil === ['inquiet', 'curieux', 'deborde', 'accro'][k] && r.offre === voulu && r.cartes === 1 && r.toutes && r.rouges === 1 && r.reflexe === ['Protéger', 'Demander', 'Demander', 'Vérifier'][k] && (c === 'toi' ? /kits\/[a-z-]+\/$/ : /kits\/#attente$/).test(r.kit),
      `${r.nom}, ${c} → ${r.offre} (${r.cartes} carte, ${r.rouges} bouton principal, kit ${r.kit}) · « ${r.acc || ''} » · prix visibles : ${r.prix}`);
}
dis(PORTES.length === 1 && PORTES[0] === true && FORMS.length === 1 && FORMS[0].source === 'quiz' && FORMS[0].consentement === 'oui' && FORMS[0].profil === 'inquiet' && FORMS[0].prenom === 'Test',
    `porte du quiz : le résultat reste caché jusqu'au prénom et à l'email, puis s'affiche (envoi : source ${FORMS[0]?.source}, profil ${FORMS[0]?.profil}) · ensuite, plus de porte sur cet appareil`);
let r = await joue(p, [1, 0, 0, 0, 1, 1, 2, 0]); dis(r.profil === 'curieux', 'égalité I 3, C 3, question 1 = C → ' + r.nom);
r = await joue(p, [0, 1, 1, 1, 0, 0, 2, 0]); dis(r.profil === 'inquiet', 'égalité I 3, C 3, question 1 = I → ' + r.nom);
r = await joue(p, [2, 0, 0, 0, 1, 1, 1, 0]); dis(r.profil === 'inquiet', 'égalité I 3, C 3, question 1 = D (hors égalité) → ' + r.nom + ' (premier profil à égalité rencontré)');
r = await joue(p, [1, 1, 1, 1, 1, 1, 1, 1], true); dis(r.profil === 'curieux', 'au clavier seulement (flèches, Entrée) → ' + r.nom);
// retour arrière
await p.goto(base + '/quiz/'); await p.click('#q-go'); await p.click('#q-rep label:nth-child(2)'); await p.waitForFunction(() => document.getElementById('q-num').textContent.startsWith('Question 2'));
await p.click('#q-retour'); dis(await p.evaluate(() => document.getElementById('q-num').textContent.startsWith('Question 1') && document.querySelector('#q-rep input:checked').value === '1'), 'bouton Retour : revient à la question 1, réponse gardée');
const envois = []; p.on('request', q => { if (q.method() !== 'GET') { const c = q.postData() || ''; if (!/umami/.test(q.url()) || /"data":\{[^}]|inquiet|curieux|deborde|accro/.test(c)) envois.push(q.url() + ' ' + c.slice(0, 600)); else console.log('    (mesure Umami sans réponse du quiz : ' + (JSON.parse(c).payload?.name || 'page vue') + ')'); } });
r = await joue(p, [0, 0, 0, 0, 0, 0, 0, 0]); dis(envois.length === 0, 'aucune réponse envoyée hors du navigateur ' + envois.join(' | '));
await p.screenshot({ path: dossier + '/quiz-resultat-ordinateur.png', fullPage: true });
const cm = await b.newContext({ viewport: { width: 375, height: 800 }, reducedMotion: 'reduce' }); await cm.route(/workers\.dev/, faux); const m = await cm.newPage();
await m.goto(base + '/quiz/'); await m.click('#q-go'); await m.screenshot({ path: dossier + '/quiz-question-mobile.png', fullPage: true });
await joue(m, [3, 3, 3, 3, 3, 3, 3, 2]); await m.screenshot({ path: dossier + '/quiz-resultat-mobile.png', fullPage: true });
dis(await m.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'résultat mobile sans débordement');
console.log(ko ? ko + ' échec(s)' : 'quiz : tout est bon'); await b.close();
