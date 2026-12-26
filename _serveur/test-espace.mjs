// Banc d'essai de l'espace privé des kits : paiement signé → emails → lien magique → lecture → limites.
// Base SQLite en mémoire à la place de D1, contenu lu dans _serveur/prive/kits. Rien ne part, rien n'est écrit en ligne.
// Usage : node _serveur/test-espace.mjs
import { DatabaseSync } from 'node:sqlite';
import { readFileSync, existsSync } from 'node:fs';
import worker from './formulaires.js';
import { SEUILS, menage } from './espace.js';

const ICI = new URL('.', import.meta.url).pathname.replace(/%20/g, ' ');
const sql = new DatabaseSync(':memory:'); sql.exec(readFileSync(ICI + 'migrations/0001_espace_kits.sql', 'utf8'));
const prep = (q, args = []) => ({ bind: (...a) => prep(q, a),
  run: async () => ({ meta: { changes: Number(sql.prepare(q).run(...args).changes) }, results: [] }),
  first: async () => sql.prepare(q).get(...args) || null, all: async () => ({ results: sql.prepare(q).all(...args) }), _lire: /^SELECT/.test(q) });
const DB = { prepare: (q) => prep(q), batch: async (l) => Promise.all(l.map((s) => (s._lire ? s.all() : s.run()))) };
const ASSETS = { fetch: async (r) => { const f = ICI + 'prive' + new URL(r.url).pathname; return existsSync(f) ? new Response(readFileSync(f)) : new Response('', { status: 404 }); } };
let journal = [], cles = new Set(), attente = [];
globalThis.fetch = async (url, o = {}) => {
  url = String(url); const c = o.body ? JSON.parse(o.body) : null;
  if (url.includes('infos.json')) return new Response(JSON.stringify({ programme: { dates: ['2027-02-04T19:00'], duree_min: 75, bonus_fin: '2027-01-20' }, passage_pack: { lien: '', prix: 150 } }));
  if (!url.startsWith('https://api.resend.com')) return new Response('{}');
  if (url.endsWith('/emails')) { const k = o.headers?.['Idempotency-Key']; if (k && cles.has(k)) return new Response('{"id":"deja"}'); if (k) cles.add(k); journal.push({ a: c.to[0], sujet: c.subject, texte: c.text, html: c.html, quand: c.scheduled_at }); return new Response(JSON.stringify({ id: 'em_' + journal.length })); }
  if (o.method === 'GET') return new Response('{}', { status: 404 });
  journal.push({ autre: o.method + ' ' + url.slice(22), corps: c }); return new Response('{}');
};
const SECRET = 'whsec_essai';
const env = { DB, ASSETS, RESEND_API_KEY: 'x', LIENS_SECRET: 'secret-local', STRIPE_WEBHOOK_SECRET: SECRET, ALERTE_A: 'veille@example.com', LIEN_KIT_PAPIERS: 'plink_pap', LIEN_KIT_DEVOIRS: 'plink_dev', LIEN_KIT_BUDGET: 'plink_bud', LIEN_PACK_KITS: 'plink_pack', LIEN_KIT_TACHES: 'plink_taches', LIEN_PROGRAMME: 'plink_prog' };
const U = 'https://lab-isaxio-formulaires.isaxio.workers.dev';
const appel = async (chemin, o = {}) => { const r = await worker.fetch(new Request(chemin.startsWith('http') ? chemin : U + chemin, { redirect: 'manual', ...o }), env, { waitUntil: (p) => attente.push(p) }); await Promise.all(attente); attente = []; return r; };
async function payer(o) {
  const t = Math.floor(Date.now() / 1000), corps = JSON.stringify({ type: 'checkout.session.completed', data: { object: { payment_status: 'paid', created: 1798100000, customer_details: { email: 'Camille@Example.com', name: 'Camille Test' }, ...o } } });
  const enc = new TextEncoder(), k = await crypto.subtle.importKey('raw', enc.encode(SECRET), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const s = Buffer.from(await crypto.subtle.sign('HMAC', k, enc.encode(t + '.' + corps))).toString('hex');
  return appel('/stripe', { method: 'POST', body: corps, headers: { 'Stripe-Signature': `t=${t},v1=${s}` } });
}
const ok = (c, m) => { console.log((c ? 'ok   ' : 'KO   ') + m); if (!c) process.exitCode = 1; };
const client = () => journal.filter((j) => j.sujet && /^camille@/i.test(j.a));
const lienDe = (j) => j.html.match(/href="([^"]*\/espace\/entrer\?t=[0-9a-f]{64})"/)?.[1];
const form = (o) => ({ method: 'POST', body: new URLSearchParams(o), headers: { 'Content-Type': 'application/x-www-form-urlencoded' } });
const cookieDe = (r) => (r.headers.get('Set-Cookie') || '').split(';')[0];

// 1. achat d'un kit sans accord pour les conseils
let r = await payer({ id: 'cs_1', payment_link: 'plink_pap', amount_total: 1400, client_reference_id: 'renonciation-1798099000' });
ok(r.status === 200 && client().length === 2 && !client()[0].quand && client()[1].quand, 'kit payé : livraison tout de suite, conseil J+2, aucun email promotionnel sans accord');
ok(/L221-28/.test(client()[0].texte) && /cgv/.test(client()[0].texte), 'livraison : renonciation confirmée par écrit et lien vers les CGV');
const lien = lienDe(client()[0]);
r = await payer({ id: 'cs_1', payment_link: 'plink_pap', amount_total: 1400, client_reference_id: 'renonciation-1798099000' });
ok(client().length === 2 && sql.prepare('SELECT COUNT(*) n FROM achats').get().n === 1, 'Stripe renvoie le même paiement : rien en double');

// 2. lien magique
const t = new URL(lien).searchParams.get('t');
for (let i = 0; i < 9; i++) await appel(lien);
r = await appel(lien); ok(r.status === 200 && sql.prepare('SELECT usages FROM liens').get().usages === 0, 'un robot qui ouvre le lien 10 fois ne consomme rien');
r = await appel('/espace/entrer', form({ t })); const cookie = cookieDe(r);
ok(r.status === 303 && /HttpOnly; Secure; SameSite=Lax/.test(r.headers.get('Set-Cookie')), 'bouton : session ouverte, cookie protégé');
for (let i = 0; i < 4; i++) await appel('/espace/entrer', form({ t }));
r = await appel('/espace/entrer', form({ t })); ok(r.status === 410, 'le lien s\'arrête après 5 ouvertures');
r = await appel('/espace/entrer?t=' + 'a'.repeat(64)); ok(r.status === 410, 'lien inventé : refusé');
ok(!JSON.stringify(sql.prepare('SELECT * FROM liens').all()).includes(t) && !JSON.stringify(sql.prepare('SELECT * FROM sessions').all()).includes(cookie.slice(5)), 'la base ne contient ni lien ni session en clair');

// 3. lecture
const lire = (c, ck = cookie, ip = '1.1.1.1') => appel(c, { headers: { Cookie: ck, 'CF-Connecting-IP': ip } });
r = await lire('/espace/'); let h = await r.text(); ok(r.status === 200 && h.includes('/espace/kit/papiers') && !h.includes('/espace/kit/budget'), 'mes kits : seulement ce qui est acheté');
r = await lire('/espace/kit/papiers'); h = await r.text();
ok(r.status === 200 && (h.match(/data-copie=/g) || []).length === 12 && (h.match(/Exemplaire personnel de camille@example\.com ·/g) || []).length === 16 && /class="fil"[^>]*>camille@example\.com</.test(h), 'kit : 12 prompts à copier, email de l\'acheteur au bas de chaque partie et en filigrane à l\'impression');
ok(/noindex/.test(r.headers.get('X-Robots-Tag')) && /no-store/.test(r.headers.get('Cache-Control')), 'kit : jamais indexé, jamais mis en cache');
r = await lire('/espace/kit/budget'); ok(r.status === 403, 'kit non acheté : refusé');
r = await lire('/espace/fichier/budget'); ok(r.status === 403, 'tableur non acheté : refusé');
for (const c of ['/espace/', '/espace/kit/papiers', '/espace/fichier/budget', '/espace/kit/taches', '/espace/fichier/taches']) { r = await appel(c); ok(r.status === 401, 'sans session : ' + c + ' refusé'); }
r = await appel('/prive/kits/50-prompts.docx'); ok(r.status === 404, 'le fichier des 50 prompts n\'a pas d\'adresse publique');
r = await appel('/prive/kits/papiers.json'); ok(r.status === 404, 'le fichier du kit n\'a pas d\'adresse publique');

// 4. pack, avec accord pour les conseils
journal = []; r = await payer({ id: 'cs_2', payment_link: 'plink_pack', amount_total: 2700, client_reference_id: 'renonciation-1798099000-conseils' });
ok(client().length === 4, 'pack avec accord : J0, J+2, J+5, J+10');
ok(client().slice(2).every((j) => /espace\/stop/.test(j.html)), 'emails promotionnels : lien pour arrêter');
r = await lire('/espace/'); h = await r.text(); ok(['papiers', 'devoirs', 'budget'].every((k) => h.includes('/espace/kit/' + k)), 'pack : les 3 kits ouverts');
r = await lire('/espace/fichier/budget'); ok(r.status === 200 && Buffer.from(await r.arrayBuffer()).subarray(0, 2).toString() === 'PK', 'pack : le tableur se télécharge');
const textes = journal.filter((j) => j.texte).map((j) => j.sujet + ' ' + j.texte).join(' ');
ok(!/[—;]/.test(textes) && !/patron|manifeste|OPCO/i.test(textes), 'emails : ni tiret long, ni point-virgule, ni mot interdit');
const stop = client()[2].html.match(/href="([^"]*espace\/stop[^"]*)"/)[1].replace(/&amp;/g, '&');
r = await appel(stop); ok(r.status === 200 && /Oui, arrêter/.test(await r.text()), 'arrêter les emails : une confirmation');
r = await appel(stop.replace(/s=[0-9a-f]{4}/, 's=0000')); ok(r.status === 403, 'arrêter les emails : signature vérifiée');

// 4 bis. le programme comprend les kits
journal = []; r = await payer({ id: 'cs_prog', payment_link: 'plink_prog', amount_total: 29700, customer_details: { email: 'eleve@example.com', name: 'Sacha' } });
const eleve = journal.filter((j) => j.a === 'eleve@example.com');
ok(r.status === 200 && eleve.some((j) => /kits/.test(j.sujet) && lienDe(j)) && eleve.some((j) => /Bienvenue/.test(j.sujet)) && sql.prepare("SELECT COUNT(*) n FROM achats WHERE email = 'eleve@example.com'").get().n === 4, 'programme : bienvenue et accès à tous les kits, dont les 50 tâches');

// 4 ter. le kit « 50 tâches » (brief du 26/12/2026) : hors du pack, fichier Word des prompts en plus
journal = []; r = await payer({ id: 'cs_t', payment_link: 'plink_taches', amount_total: 5900, client_reference_id: 'renonciation-1798099000', customer_details: { email: 'noa@example.com', name: 'Noa' } });
const noa = journal.filter((j) => j.a === 'noa@example.com');
ok(r.status === 200 && noa.length === 2 && /50 tâches/.test(noa[0].sujet) && sql.prepare("SELECT COUNT(*) n FROM achats WHERE email = 'noa@example.com'").get().n === 1, '50 tâches : payé, livré, un seul kit ouvert');
ok(!/5 relances|au début du kit/.test(noa[1].texte) && !/[—;]/.test(noa.map((j) => j.texte).join(' ')), '50 tâches : l\'email J+2 ne cite pas une carte mémo qui n\'est pas la sienne');
r = await appel('/espace/entrer', form({ t: new URL(lienDe(noa[0])).searchParams.get('t') })); const cn = cookieDe(r);
r = await lire('/espace/kit/taches', cn); h = await r.text();
ok(r.status === 200 && (h.match(/data-copie=/g) || []).length === 51 && (h.match(/<article [^>]*id="fiche-/g) || []).length === 50 && (h.match(/href="#fiche-/g) || []).length === 50 && (h.match(/href="#categorie-/g) || []).length === 10, '50 tâches : 50 fiches, 51 prompts à copier, sommaire vers chaque catégorie et chaque fiche');
ok(!/~~~|\{\{|\*\*|undefined/.test(h) && (h.match(/Exemplaire personnel de noa@example\.com/g) || []).length > 50 && /class="fil"[^>]*>noa@example\.com</.test(h), '50 tâches : ni balise ni trou dans le texte, email de l\'acheteur partout');
const ordre = ['id="couverture"', 'id="sommaire"', 'id="utiliser"', 'id="reflexes"', 'id="outil"', 'id="fiche-1"', 'id="fiche-50"', 'id="commencer"', 'id="memo"', 'id="cercle"'].map((x) => h.indexOf(x));
ok(ordre.every((x, i) => x > (ordre[i - 1] ?? 0)), '50 tâches : pages dans l\'ordre du brief');
r = await lire('/espace/fichier/taches', cn); ok(r.status === 200 && /50-prompts/.test(r.headers.get('Content-Disposition')) && Buffer.from(await r.arrayBuffer()).subarray(0, 2).toString() === 'PK', '50 tâches : le fichier des prompts se télécharge');
r = await lire('/espace/kit/taches'); ok(r.status === 403, '50 tâches : le pack ne l\'ouvre pas');
r = await lire('/espace/fichier/taches'); ok(r.status === 403, '50 tâches : fichier des prompts refusé sans achat');
r = await lire('/espace/fichier/papiers'); ok(r.status === 404, 'kit sans fichier : page inconnue');

// 5. retrouver mes kits
const O = { Origin: 'https://lab.isaxio.com', 'Content-Type': 'application/json' };
const demander = (email, ip, h = O) => appel('/espace/lien', { method: 'POST', body: JSON.stringify({ email }), headers: { ...h, 'CF-Connecting-IP': ip } });
journal = []; const a = await demander('camille@example.com', '2.2.2.2'), b = await demander('inconnu@example.com', '2.2.2.3');
ok(a.status === b.status && (await a.text()) === (await b.text()) && journal.length === 1, 'retrouver : même réponse pour tous, email seulement à l\'acheteur');
ok((await appel(lienDe(journal[0]))).status === 200, 'retrouver : le nouveau lien marche');
await demander('camille@example.com', '2.2.2.2'); await demander('camille@example.com', '2.2.2.2');
ok((await demander('camille@example.com', '2.2.2.9')).status === 429, 'retrouver : 3 demandes par heure et par adresse');
ok((await demander('camille@example.com', '3.3.3.3', { ...O, Origin: 'https://ailleurs.example' })).status === 403, 'retrouver : refusé depuis un autre site');

// 6. partage anormal
journal = []; for (let i = 0; i <= SEUILS.ips + 3; i++) await lire('/espace/kit/papiers', cookie, '9.9.9.' + i);
ok(journal.filter((j) => /usage inhabituel/.test(j.sujet || '')).length === 1 && (await lire('/espace/')).status === 200, 'partage : une seule alerte à Renaud, personne n\'est bloqué');
ok(!JSON.stringify(sql.prepare('SELECT * FROM ouvertures').all()).includes('9.9.9.'), 'aucune adresse IP en clair');

// 7. pannes et ménage
journal = []; r = await payer({ id: 'cs_3', payment_link: 'plink_inconnu', amount_total: 1400 });
ok(client().length === 0 && journal.some((j) => /Erreur/.test(j.sujet || '')), 'paiement non reconnu : Renaud est prévenu, rien n\'est livré au hasard');
sql.exec('UPDATE sessions SET expire = 1'); ok((await lire('/espace/')).status === 401, 'session expirée : refusée');
sql.exec('UPDATE liens SET expire = 1'); await menage(env); ok(sql.prepare('SELECT COUNT(*) n FROM sessions').get().n === 0 && sql.prepare('SELECT COUNT(*) n FROM liens').get().n === 0, 'ménage du matin : liens et sessions périmés effacés');
