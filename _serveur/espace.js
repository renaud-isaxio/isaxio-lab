// Isaxio Lab · l'espace privé des kits (brief du 24/12/2026, §8.4).
// Un acheteur reçoit un lien magique par email. Il ouvre une session de 30 jours et lit ses kits en ligne.
//   POST /espace/lien      le formulaire « Retrouver mes kits » du site (même réponse, acheteur ou non)
//   GET  /espace/entrer    page avec un bouton (les robots qui ouvrent les liens des emails ne consomment rien)
//   POST /espace/entrer    vérifie le lien, ouvre la session
//   GET  /espace/ , /espace/kit/<id> , /espace/fichier/<id>
//   GET|POST /espace/stop  arrêter les emails de conseils après un achat
// Le contenu est privé : _serveur/prive/kits/*.json, ignoré par git, lu par le binding ASSETS.
// Stockage : base D1 (binding DB). On n'y garde ni lien, ni session, ni adresse IP en clair, seulement des empreintes.
// Aucune protection n'est absolue : l'email de l'acheteur est écrit sur chaque fiche, et Renaud est prévenu d'un usage anormal. Personne n'est bloqué.

export const BASE = 'https://lab-isaxio-formulaires.isaxio.workers.dev';
const LAB = 'https://lab.isaxio.com';
const RENAUD = 'renaud@isaxio.com';
const DE = 'Renaud · Isaxio Lab <renaud@isaxio.com>';
export const KITS = { papiers: "L'IA pour tes papiers et courriers", devoirs: "Devoirs et révisions avec l'IA", budget: 'Ton budget familial clair en 20 minutes',
  taches: "50 tâches que tu ne feras plus jamais à la main avec l'IA" };
export const PRODUITS = { 'kit-papiers': ['papiers'], 'kit-devoirs': ['devoirs'], 'kit-budget': ['budget'], 'pack-kits': ['papiers', 'devoirs', 'budget'],
  'kit-taches': ['taches'],   // vendu seul, hors du pack (décision de Renaud, 26/12/2026)
  'kits-programme': ['papiers', 'devoirs', 'budget', 'taches'] };   // tous les kits, compris dans le programme
// le fichier à télécharger d'un kit : [fichier privé, nom donné à l'acheteur, type]
const FICHIERS_KIT = { budget: ['budget-familial.xlsx', 'budget-familial-isaxio.xlsx', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'],
  taches: ['50-prompts.docx', '50-prompts-isaxio.docx', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'] };
const H = 3600, J = 24 * H;
export const SEUILS = { ips: 8, ouvertures: 60 };   // adresses différentes en 7 jours, ouvertures en 24 h
const USAGES_MAX = 5;

const enc = new TextEncoder();
const maintenant = () => Math.floor(Date.now() / 1000);
const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const typo = (s) => esc(s).replace(/ ([?!:»])/g, '\u202f$1').replace(/« /g, '«\u202f').replace(/(\d) (€|h|min)(?![a-zà-ÿ])/g, '$1\u202f$2');
const empreinte = async (t) => hex(await crypto.subtle.digest('SHA-256', enc.encode(t)));
async function hmac(env, t) {
  if (!env.LIENS_SECRET) throw new Error('LIENS_SECRET manque');
  const k = await crypto.subtle.importKey('raw', enc.encode(env.LIENS_SECRET), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return hex(await crypto.subtle.sign('HMAC', k, enc.encode(t)));
}
const hasard = () => hex(crypto.getRandomValues(new Uint8Array(32)));
const base = (env) => env.BASE_ESPACE || BASE;

// ───────── liens magiques
// Le lien d'un achat est calculé à partir du paiement : si Stripe renvoie le même événement, l'email est identique et Resend ne l'envoie qu'une fois.
export async function creerLienMagique(env, email, { graine, duree } = {}) {
  const jeton = graine ? await hmac(env, 'lien.' + graine) : hasard();
  await env.DB.prepare('INSERT OR IGNORE INTO liens (hash, email, expire) VALUES (?, ?, ?)').bind(await empreinte(jeton), email, maintenant() + duree).run();
  return `${base(env)}/espace/entrer?t=${jeton}`;
}
export async function enregistrerAchat(env, stripe, email, produit, renonciation) {
  const t = maintenant();
  await env.DB.batch(PRODUITS[produit].map((k) => env.DB.prepare('INSERT OR IGNORE INTO achats (stripe, kit, email, produit, renonciation, le) VALUES (?, ?, ?, ?, ?, ?)').bind(stripe, k, email, produit, renonciation || '', t)));
}
export const lienStop = async (env, email) => `${base(env)}/espace/stop?e=${encodeURIComponent(email)}&s=${await hmac(env, 'stop.' + email)}`;

async function resend(env, methode, chemin, corps, cle) {
  const h = { Authorization: 'Bearer ' + env.RESEND_API_KEY, 'Content-Type': 'application/json' };
  if (cle) h['Idempotency-Key'] = cle;
  const r = await fetch((env.RESEND_URL || 'https://api.resend.com') + chemin, { method: methode, headers: h, body: corps ? JSON.stringify(corps) : undefined });
  if (!r.ok && r.status !== 404) throw new Error(chemin.split('/')[1] + ' ' + r.status);
  return r;
}
const emailHtml = (paras) => '<div style="font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.55;color:#1a1612;max-width:560px">' + paras.map((p) => `<p>${p}</p>`).join('') + '</div>';
const emailTexte = (paras) => paras.map((p) => p.replace(/<br>/g, '\n').replace(/<a href="([^"]+)">([^<]*)<\/a>/g, '$2 : $1').replace(/<[^>]+>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&')).join('\n\n');

// ───────── page « Retrouver mes kits » : demande d'un nouveau lien
export async function demanderLien(req, env, ctx) {
  const origine = env.ORIGINE_SITE || LAB;
  const rep = (corps, statut) => new Response(statut === 204 ? null : JSON.stringify(corps), { status: statut, headers: { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': origine,
    'Access-Control-Allow-Methods': 'POST', 'Access-Control-Allow-Headers': 'Content-Type', Vary: 'Origin' } });
  if (req.headers.get('Origin') !== origine) return new Response('Origine refusée', { status: 403 });
  if (req.method === 'OPTIONS') return rep(null, 204);
  if (req.method !== 'POST') return rep({ ok: false }, 405);
  let d; try { d = await req.json(); } catch { return rep({ ok: false }, 400); }
  if (d.site_web) return rep({ ok: true }, 200);
  const email = String(d.email || '').trim().toLowerCase();
  if (!/^[^\s@]{1,64}@[^\s@]{1,190}\.[a-z]{2,}$/i.test(email)) return rep({ ok: false, raison: 'email' }, 400);
  const t = maintenant(), qui = ['e.' + await hmac(env, 'e.' + email), 'i.' + await hmac(env, 'i.' + (req.headers.get('CF-Connecting-IP') || '?'))];
  const n = await env.DB.batch(qui.map((q) => env.DB.prepare('SELECT COUNT(*) AS n FROM demandes WHERE qui = ? AND le > ?').bind(q, t - H)));
  if (n[0].results[0].n >= 3 || n[1].results[0].n >= 10) return rep({ ok: false, raison: 'trop' }, 429);
  await env.DB.batch(qui.map((q) => env.DB.prepare('INSERT INTO demandes (qui, le) VALUES (?, ?)').bind(q, t)));
  // la suite se fait après la réponse : le temps de réponse ne dit pas si l'adresse est celle d'un acheteur
  ctx.waitUntil((async () => {
    try {
      const a = await env.DB.prepare('SELECT 1 AS x FROM achats WHERE email = ? LIMIT 1').bind(email).first();
      if (!a) return;
      const lien = await creerLienMagique(env, email, { duree: J });
      const paras = ['Bonjour,', 'Voilà ton nouveau lien pour ouvrir tes kits :', `<a href="${lien}">Ouvrir mes kits</a>`, 'Il marche pendant 24 heures. Il est personnel, garde-le pour toi.',
        'Tu n\'as rien demandé ? Ignore cet email, il ne se passera rien.', 'Renaud, Isaxio Lab'];
      await resend(env, 'POST', '/emails', { from: DE, to: [email], reply_to: RENAUD, subject: 'Ton lien pour ouvrir tes kits', html: emailHtml(paras), text: emailTexte(paras) });
    } catch (e) { const { alerte } = await import('./veille.js'); await alerte(env, 'espace', e.message); }
  })());
  return rep({ ok: true }, 200);
}

// ───────── pages
export const CSS = `@font-face{font-family:Archivo;src:url(${LAB}/media/Archivo-latin.woff2) format("woff2");font-weight:100 900;font-stretch:62% 125%;font-display:swap}
:root{--ink:#17130f;--red:#b82a20;--paper:#ebe7de;--card:#f6f3ec;--g1:#5f5952;--g3:#d3cdc1}*{box-sizing:border-box;margin:0}html{scroll-behavior:smooth}
body{font:500 18px/1.5 Archivo,system-ui,sans-serif;color:var(--ink);background:var(--paper)}.p{max-width:860px;margin:0 auto;padding:16px clamp(16px,4vw,32px) 80px}
header{border-top:7px solid var(--ink);padding:14px 0;margin-bottom:28px;border-bottom:2px solid var(--ink);display:flex;flex-wrap:wrap;gap:8px 20px;justify-content:space-between;font-weight:800;font-size:15px}
a{color:var(--red);font-weight:700}h1,h2{font-weight:880;font-stretch:76%;text-transform:uppercase;line-height:.95;letter-spacing:-.01em;text-wrap:balance}h1{font-size:clamp(40px,8vw,76px)}h2{font-size:clamp(28px,5vw,44px)}
h3{font-size:16px;font-weight:800;margin-top:22px}.intro{font-size:20px;margin-top:16px;max-width:36em}.c{background:var(--card);border:3px solid var(--ink);border-radius:14px;padding:clamp(18px,4vw,34px);margin-top:26px;scroll-margin-top:16px}
.btn{display:inline-block;font:800 17px/1.2 Archivo,system-ui,sans-serif;background:var(--ink);color:var(--paper);border:0;border-radius:10px;padding:14px 20px;text-decoration:none;cursor:pointer;margin:14px 10px 0 0}.btn.r{background:var(--red);color:#fff}.btn:active{transform:scale(.98)}
:focus-visible{outline:3px solid var(--red);outline-offset:3px}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:500 17px/1.5 Archivo,system-ui,sans-serif;background:#fff;border:2px solid var(--ink);border-radius:10px;padding:16px;margin-top:8px}
ul,ol{padding-left:22px}li{margin-top:7px}.s li{break-inside:avoid}.s{columns:2;column-gap:34px;margin-top:14px}.n{color:var(--red);font-size:16px;font-weight:800}.ex{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:8px}.ex p{border-top:2px solid var(--ink);padding-top:8px}
.ex b,.ex2 b{display:block}.piege{background:#f2c9bf;border-radius:10px;padding:14px 16px;margin-top:22px}.f{margin-top:22px;padding-top:10px;border-top:1px solid var(--g3);font-size:14px;color:var(--g1)}.note{font-size:15px;color:var(--g1);margin-top:14px}table{width:100%;border-collapse:collapse;margin-top:12px}td{padding:8px 8px 8px 0;border-top:1px solid var(--g3);vertical-align:top}
.jours label{display:flex;gap:12px;padding:10px 0;border-top:1px solid var(--g3);cursor:pointer}.jours input{width:24px;height:24px;flex:none;accent-color:var(--red)}@media(max-width:640px){.s{columns:1}.ex{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
@media print{@page{size:A4;margin:12mm}body{background:#fff;font-size:11pt;line-height:1.4}.p{max-width:none;padding:0}header a,.btn,.non-imp{display:none!important}.c{border:0;padding:0;margin:0;background:#fff;break-before:page}pre{font-size:10.5pt;padding:8pt}h2{font-size:22pt;padding-top:5pt}h3{margin-top:9pt;font-size:11pt}.piege{border:1pt solid var(--ink);margin-top:9pt;padding:7pt}.f{position:static;font-size:9pt}}`;
const JS = `document.addEventListener('click',function(e){var b=e.target.closest('[data-copie]');if(!b)return;var t=document.getElementById(b.dataset.copie).textContent,o='Copier le prompt';
function ok(){b.textContent='Copié, colle-le dans ton assistant';setTimeout(function(){b.textContent=o},2600)}function sel(){var r=document.createRange();r.selectNodeContents(document.getElementById(b.dataset.copie));var s=getSelection();s.removeAllRanges();s.addRange(r);b.textContent='Sélectionné, copie-le'}
if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(ok,sel);else sel()});
document.querySelectorAll('[data-imprime]').forEach(function(b){b.addEventListener('click',function(){print()})});
document.querySelectorAll('[data-jour]').forEach(function(i){var k='defi-'+i.dataset.jour;try{i.checked=localStorage.getItem(k)==='1'}catch(x){}i.addEventListener('change',function(){try{localStorage.setItem(k,i.checked?'1':'0')}catch(x){}})});`;

// kit « 50 tâches » : mêmes éléments, plus une couverture et un bandeau par catégorie. À l'impression : A4, marges de 18 mm, une fiche par page.
// Sans ligatures : sinon « fiche » se copie « fche » depuis le PDF.
export const CSS_TACHES = `.couv .n{margin-bottom:14px}.couv .intro{font-size:22px}.gain{margin-top:16px}.cat{font-weight:800;border-bottom:2px solid var(--ink);padding-bottom:10px;margin-bottom:16px}.cat+.piege{margin:0 0 18px}.c>p,.c>ol,.c>ul{margin-top:14px}.c>h2+p{margin-top:16px}.piege b{display:inline}
.som h3{margin-top:18px}.som ol{margin-top:4px}.som a{color:inherit}.som h3 a{color:var(--red)}.som .pg{display:none}
@media print{body{font-variant-ligatures:none}pre{font-variant-ligatures:none}.couv{min-height:225mm;display:flex;flex-direction:column;justify-content:center;border-top:7px solid var(--ink)!important}.couv h1{font-size:52pt}.couv .intro{font-size:15pt}header{display:none}#couverture{break-before:auto}.som{columns:2;column-gap:10mm}.som section{break-inside:avoid}.som h3{font-size:10pt;margin-top:7pt}.som li{margin-top:1.5pt;font-size:9pt;line-height:1.3}.som a{text-decoration:none}
.c .f{display:none}.c>p,.c>ol,.c>ul{margin-top:7pt}li{margin-top:4pt}.intro{font-size:12.5pt;margin-top:8pt}.gain{margin-top:8pt}h2,h3,.cat,.fk-t{break-after:avoid}pre,.piege,li{break-inside:avoid}.cat{margin-bottom:10pt;padding-bottom:5pt;font-size:10pt}.cat+.piege{margin:0 0 10pt}}`;
const PAGE_TACHES = (pied) => `@media print{@page{size:A4;margin:18mm;@bottom-center{content:"${pied} · " counter(page);font:9pt Arial,sans-serif;color:#5f5952}}}`;
export const PIED_TACHES = 'Isaxio Lab · Kit personnel';
export const cssTaches = (email) => CSS_TACHES + PAGE_TACHES(email ? `${PIED_TACHES} · Exemplaire personnel de ${email.replace(/[^\w.@+-]/g, '')}` : PIED_TACHES);

const filigrane = (email) => { const m = email.replace(/[^\w.@+-]/g, ''); // ne laisse passer que des caractères sûrs dans la feuille de style
  return { css: `.fil{display:none}@media print{@page{margin:12mm 12mm 16mm;@bottom-center{content:"Exemplaire personnel de ${m}";font:9pt Arial,sans-serif;color:#5f5952}}.fil{display:block;position:fixed;top:45%;left:0;right:0;text-align:center;transform:rotate(-28deg);font-size:26pt;font-weight:800;color:#17130f;opacity:.09;overflow-wrap:anywhere}}`, html: `<p class="fil" aria-hidden="true">${esc(m)}</p>` }; };
function page(titre, corps, { statut = 200, entetes = {}, droite = '', email = '', css = '' } = {}) {
  const f = email ? filigrane(email) : { css: '', html: '' };
  const nonce = hasard().slice(0, 24);
  return new Response(`<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>${esc(titre)} · Isaxio Lab</title><link rel="icon" href="${LAB}/favicon.svg"><style nonce="${nonce}">${CSS}${f.css}${css}</style></head><body>${f.html}<div class="p"><header><span>Isaxio Lab</span><nav>${droite}</nav></header><main>${corps}</main></div><script nonce="${nonce}">${JS}</script></body></html>`,
    { status: statut, headers: { 'Content-Type': 'text/html; charset=utf-8', 'X-Robots-Tag': 'noindex, nofollow, noarchive', 'Cache-Control': 'private, no-store', 'Referrer-Policy': 'no-referrer', 'X-Content-Type-Options': 'nosniff',
      'Content-Security-Policy': `default-src 'none'; style-src 'nonce-${nonce}'; script-src 'nonce-${nonce}'; font-src ${LAB}; img-src ${LAB}; form-action 'self'; frame-ancestors 'none'; base-uri 'none'`, ...entetes } });
}
const retrouver = `<a class="btn r" href="${LAB}/kits/retrouver/">Recevoir un nouveau lien</a>`;
const refus = (titre, texte, statut = 403) => page(titre, `<h1>${typo(titre)}</h1><p class="intro">${typo(texte)}</p>${retrouver}<p class="note">Un souci ? Écris à <a href="mailto:${RENAUD}">${RENAUD}</a>.</p>`, { statut });

async function lireLien(env, jeton) {
  if (!/^[0-9a-f]{64}$/.test(jeton || '')) return null;
  const l = await env.DB.prepare('SELECT hash, email, expire, usages FROM liens WHERE hash = ?').bind(await empreinte(jeton)).first();
  return l && l.expire > maintenant() && l.usages < USAGES_MAX ? l : null;
}
async function entrer(req, env) {
  const perime = () => refus('Ce lien ne marche plus.', 'Un lien dure quelques jours et s\'ouvre un petit nombre de fois. Demande-en un nouveau avec l\'email de ton achat, il arrive en une minute.', 410);
  if (req.method === 'GET') {
    const t = new URL(req.url).searchParams.get('t');
    if (!(await lireLien(env, t))) return perime();
    return page('Ouvrir mes kits', `<h1>Tes kits sont prêts</h1><p class="intro">Tu restes connecté 30 jours sur cet appareil.</p><form method="post" action="/espace/entrer"><input type="hidden" name="t" value="${t}"><button class="btn r">Ouvrir mes kits</button></form>`);
  }
  if (req.method !== 'POST') return new Response('', { status: 405 });
  const l = await lireLien(env, String((await req.formData()).get('t') || ''));
  if (!l) return perime();
  // le compteur est vérifié dans la même requête : deux ouvertures simultanées ne passent pas la limite
  const u = await env.DB.prepare('UPDATE liens SET usages = usages + 1 WHERE hash = ? AND usages < ?').bind(l.hash, USAGES_MAX).run();
  if (!u.meta.changes) return perime();
  const s = hasard();
  await env.DB.prepare('INSERT INTO sessions (hash, email, expire) VALUES (?, ?, ?)').bind(await empreinte(s), l.email, maintenant() + 30 * J).run();
  return new Response(null, { status: 303, headers: { Location: '/espace/', 'Set-Cookie': `kits=${s}; Path=/espace; Max-Age=${30 * J}; HttpOnly; Secure; SameSite=Lax`, 'Cache-Control': 'no-store' } });
}
async function session(req, env) {
  const c = (req.headers.get('Cookie') || '').match(/(?:^|;\s*)kits=([0-9a-f]{64})(?:;|$)/);
  if (!c) return null;
  const s = await env.DB.prepare('SELECT hash, email, expire FROM sessions WHERE hash = ?').bind(await empreinte(c[1])).first();
  return s && s.expire > maintenant() ? s : null;
}
const kitsDe = async (env, email) => (await env.DB.prepare('SELECT DISTINCT kit FROM achats WHERE email = ?').bind(email).all()).results.map((r) => r.kit).filter((k) => KITS[k]);

// usage anormal : Renaud est prévenu une fois par semaine et par acheteur, rien n'est bloqué
async function noter(req, env, email, kit) {
  const t = maintenant(), ip = (await hmac(env, 'ip.' + (req.headers.get('CF-Connecting-IP') || '?'))).slice(0, 24);
  await env.DB.prepare('INSERT INTO ouvertures (email, kit, ip, le) VALUES (?, ?, ?, ?)').bind(email, kit, ip, t).run();
  const [a, b] = await env.DB.batch([env.DB.prepare('SELECT COUNT(DISTINCT ip) AS n FROM ouvertures WHERE email = ? AND le > ?').bind(email, t - 7 * J), env.DB.prepare('SELECT COUNT(*) AS n FROM ouvertures WHERE email = ? AND le > ?').bind(email, t - J)]);
  const ips = a.results[0].n, ouv = b.results[0].n;
  if (ips <= SEUILS.ips && ouv <= SEUILS.ouvertures) return;
  const semaine = String(Math.floor(t / (7 * J)));
  const s = await env.DB.prepare('INSERT OR IGNORE INTO signalements (email, semaine) VALUES (?, ?)').bind(email, semaine).run();
  if (!s.meta.changes) return;
  const paras = [`Usage inhabituel d'un kit : ${esc(email)}`, `${ips} connexions différentes en 7 jours, ${ouv} ouvertures en 24 h.`, 'Rien n\'est bloqué. Ça peut être une famille avec plusieurs appareils, ou un lien partagé. À toi de voir s\'il faut lui écrire.'];
  await resend(env, 'POST', '/emails', { from: DE, to: [RENAUD], subject: '[Lab] Kit : usage inhabituel', html: emailHtml(paras), text: emailTexte(paras) }, 'usage-' + (await empreinte(email)).slice(0, 20) + '-' + semaine);
}

const lireJson = async (env, nom) => { const r = await env.ASSETS.fetch(new Request(`https://prive.local/kits/${nom}.json`)); if (!r.ok) throw new Error('kit absent : ' + nom); return r.json(); };
const li = (x) => `<li>${typo(x)}</li>`;

export function rendreKit(K, C, email) {
  const pied = `<p class="f">Exemplaire personnel de ${esc(email)} · Isaxio Lab · merci de ne pas le partager</p>`;
  const pro = K.gamme === 'metier';
  const fiches = K.fiches.map((f, i) => `<article class="c" id="fiche-${i + 1}"><p class="n">Fiche ${i + 1}</p><h2>${typo(f.t)}</h2><p class="intro">${typo(f.situation)}</p>
<h3>Ce que tu donnes à l'IA</h3><p>${typo(f.donne)}</p><h3>Ce que tu masques</h3><p>${typo(f.masque)}</p>
<h3>Le prompt à copier</h3><pre id="p${i + 1}">${esc(f.prompt)}</pre><button class="btn r" type="button" data-copie="p${i + 1}">Copier le prompt</button>
<h3>Exemple inventé</h3><div class="ex"><p><b>Avant</b>${typo(f.avant)}</p><p><b>Après</b>${typo(f.apres)}</p></div>
<h3>La relance utile</h3><p>« ${typo(f.relance)} »</p><h3>Ce que tu vérifies</h3><ul>${f.verif.map(li).join('')}</ul><div class="piege"><b>Le piège à éviter.</b> ${typo(f.piege)}</div>${pied}</article>`).join('');
  return `<h1>${typo(K.nom)}</h1><p class="intro">${typo(K.accroche)}</p>
<button class="btn non-imp" type="button" data-imprime>Imprimer ou enregistrer en PDF</button>${K.tableur ? '<a class="btn r" href="/espace/fichier/budget">Télécharger le tableur</a>' : ''}
<nav class="non-imp" aria-label="Sommaire"><h3>Le sommaire</h3><ol class="s">${K.fiches.map((f, i) => `<li><a href="#fiche-${i + 1}">${typo(f.t)}</a></li>`).join('')}</ol><p><a href="#memo">La carte mémo</a> · <a href="#defi">Le défi 7 jours</a></p></nav>
<section class="c"><h2>Mode d'emploi en 3 minutes</h2><ol>${C.etapes.map(li).join('')}</ol><h3>Ce que tu ne colles jamais</h3><table>${C.jamais.map(([a, b]) => `<tr><td>${typo(a)}</td><td>${typo(b)}</td></tr>`).join('')}</table><p class="note">${typo(K.limite)}</p>${pied}</section>
<section class="c" id="memo"><h2>La carte mémo</h2><h3>Les 5 ingrédients d'une bonne demande</h3><ol>${C.ingredients.map(([a, b, c]) => `<li><b>${typo(a)}.</b> ${typo(b)} « ${typo(c)} »</li>`).join('')}</ol><h3>Les 5 relances quand la réponse ne te va pas</h3><ol>${C.relances.map(([a, b]) => `<li><b>${typo(a)}.</b> « ${typo(b)} »</li>`).join('')}</ol>${pied}</section>
${fiches}
<section class="c jours" id="defi"><h2>Défi 7 jours</h2><p class="intro">Dix minutes par jour, pas plus.</p>${K.defi.map((d, i) => `<label><input type="checkbox" data-jour="${esc(K.id)}-${i + 1}"><span><b>Jour ${i + 1}.</b> ${typo(d)}</span></label>`).join('')}${pied}</section>
<section class="c"><h2>Et après ?</h2>${pro ? `<p class="intro">On regarde ta journée ensemble : 15 minutes, offertes.</p><a class="btn r" href="${LAB}/dirigeants/">Réserver mon scan offert</a>`
    : `<p class="intro">${typo('Tu préfères pratiquer en direct avec moi ? Le cours du mercredi midi dure une heure, en visio, et coûte 29 €.')}</p><a class="btn r" href="${LAB}/ia-au-quotidien/">Choisir mon mercredi</a>`}${pied}</section>`;
}

// « 50 tâches » suit les 3 réflexes et a ses propres pages : le texte vient de CONTENU-KIT.md (fabrique_taches.py), rien n'est écrit ici.
// Sans email : la version maître, pour Renaud (pdf.mjs).
export function rendreTaches(K, email) {
  const pied = email ? `<p class="f">Exemplaire personnel de ${esc(email)} · Isaxio Lab · merci de ne pas le partager</p>` : '';
  const p2 = (b, t) => `<b>${b}\u202f:</b> ${typo(t)}`;
  const texte = (x) => `<section class="c" id="${x.id}"><h2>${typo(x.t)}</h2>${x.html}${pied}</section>`;
  const pg = (id) => `<span class="pg" data-pg="${id}"></span>`;
  const lien = (x) => `<li><a href="#${x.id}">${typo(x.t)}</a>${pg(x.id)}</li>`;
  const fiche = (f) => {
    const cat = K.cats[f.cat - 1], tete = K.fiches.find((x) => x.cat === f.cat) === f;
    return `<article class="c" id="fiche-${f.n}">${tete ? `<p class="cat" id="categorie-${cat.n}">Catégorie ${cat.n} · ${typo(cat.nom)}</p>${cat.note ? `<div class="piege">${typo(cat.note)}</div>` : ''}` : ''}<p class="n">Fiche ${f.n}</p><h2>${typo(f.t)}</h2><p class="intro">${typo(f.accroche)}</p>
<p class="gain">${p2('Temps gagné', f.gain)}</p><p>${p2("Ce que tu donnes à l'IA", f.donne)}</p><h3>Demander</h3>${f.demander.map((d, i) => { const id = `p${f.n}${i ? '-' + (i + 1) : ''}`;
      return `${d.avant ? `<p>${typo(d.avant)}</p>` : ''}<pre id="${id}">${esc(d.prompt)}</pre><button class="btn r" type="button" data-copie="${id}">Copier le prompt</button>`; }).join('')}
<p>${p2('Vérifier', f.verifier)}</p><div class="piege">${p2('Protéger', f.proteger)}</div>${pied}</article>`;
  };
  return `<section class="couv" id="couverture"><p class="n">${typo(K.rub)}</p><h1>${typo(K.nom)}</h1><p class="intro"><b>${typo(K.accroche)}</b></p><p class="intro">${typo(K.outils)}</p><p class="note"><i>${typo(K.auteurs)}</i></p>
<button class="btn non-imp" type="button" data-imprime>Imprimer ou enregistrer en PDF</button><a class="btn r non-imp" href="/espace/fichier/taches">Télécharger les 50 prompts (Word)</a></section>
<nav class="c" id="sommaire" aria-label="Sommaire"><h2>Sommaire</h2><div class="som"><section><h3>Avant les fiches</h3><ul>${K.avant.map(lien).join('')}</ul></section>
${K.cats.map((c) => { const fs = K.fiches.filter((f) => f.cat === c.n); return `<section><h3><a href="#categorie-${c.n}">${c.n}. ${typo(c.nom)}</a></h3><ol start="${fs[0].n}">${fs.map((f) => lien({ id: 'fiche-' + f.n, t: f.t })).join('')}</ol></section>`; }).join('')}
<section><h3>Après les fiches</h3><ul>${K.apres.map(lien).join('')}</ul></section></div>${pied}</nav>
${K.avant.map(texte).join('')}${K.fiches.map(fiche).join('')}${K.apres.map(texte).join('')}`;
}

async function stop(req, env) {
  const d = req.method === 'POST' ? await req.formData() : new URL(req.url).searchParams;
  const email = String(d.get('e') || '').toLowerCase(), s = String(d.get('s') || '');
  if (!email || s !== await hmac(env, 'stop.' + email)) return refus('Ce lien ne marche pas.', 'Réponds simplement à l\'email, et je m\'en occupe.');
  if (req.method !== 'POST') return page('Arrêter les emails', `<h1>Arrêter les emails de conseils ?</h1><p class="intro">Tu gardes l'accès à tes kits.</p><form method="post" action="/espace/stop"><input type="hidden" name="e" value="${esc(email)}"><input type="hidden" name="s" value="${esc(s)}"><button class="btn r">Oui, arrêter</button></form>`);
  const r = await resend(env, 'GET', '/contacts/' + encodeURIComponent(email));
  if (r.status !== 404) {
    const pr = (await r.json()).properties || {}, ids = String((pr.PROMO_IDS && typeof pr.PROMO_IDS === 'object' ? pr.PROMO_IDS.value : pr.PROMO_IDS) || '');
    for (const id of ids.split(',').filter(Boolean)) await resend(env, 'POST', `/emails/${id}/cancel`).catch(() => {});   // déjà parti : rien à annuler
    await resend(env, 'PATCH', '/contacts/' + encodeURIComponent(email), { unsubscribed: true, properties: { PROMO_IDS: '' } });
  }
  return page('C\'est noté', '<h1>C\'est noté</h1><p class="intro">Tu ne recevras plus ces emails. Tes kits restent ouverts.</p>');
}

export async function espace(req, env, ctx) {
  if (!env.DB) return refus('L\'espace n\'est pas encore ouvert.', 'Reviens un peu plus tard.', 503);
  const chemin = new URL(req.url).pathname.replace(/\/$/, '') || '/';
  try {
    if (chemin === '/espace/lien') return await demanderLien(req, env, ctx);
    if (chemin === '/espace/entrer') return await entrer(req, env);
    if (chemin === '/espace/stop') return await stop(req, env);
    const s = await session(req, env);
    if (!s) return refus('Ouvre tes kits avec ton lien.', 'Le lien est dans l\'email reçu après ton achat. Il a expiré, ou tu as changé d\'appareil ? Demandes-en un nouveau.', 401);
    if (chemin === '/espace/sortir' && req.method === 'POST') {
      await env.DB.prepare('DELETE FROM sessions WHERE hash = ?').bind(s.hash).run();
      return new Response(null, { status: 303, headers: { Location: LAB + '/kits/', 'Set-Cookie': 'kits=; Path=/espace; Max-Age=0; HttpOnly; Secure; SameSite=Lax' } });
    }
    if (req.method !== 'GET') return new Response('', { status: 405 });
    const miens = await kitsDe(env, s.email);
    if (chemin === '/espace') {
      return page('Mes kits', `<h1>Mes kits</h1><p class="intro">Commence par la fiche qui ressemble à ta semaine. Cinq minutes suffisent.</p>${miens.map((k) => `<section class="c"><h2>${typo(KITS[k])}</h2><a class="btn r" href="/espace/kit/${k}">Ouvrir ce kit</a></section>`).join('')}
<form method="post" action="/espace/sortir"><button class="btn">Me déconnecter</button></form><p class="note">Connecté avec ${esc(s.email)}. Une question ? <a href="mailto:${RENAUD}">${RENAUD}</a></p>`);
    }
    const m = chemin.match(/^\/espace\/(kit|fichier)\/([a-z-]+)$/), id = m && m[2];
    if (!m || !KITS[id]) return refus('Cette page n\'existe pas.', 'Retourne à la liste de tes kits.', 404);
    if (!miens.includes(id)) return refus('Ce kit n\'est pas dans ton espace.', 'Tu l\'as peut-être acheté avec une autre adresse email.');
    ctx.waitUntil(noter(req, env, s.email, id).catch((e) => console.error('noter', e.message)));
    if (m[1] === 'fichier') {
      if (!FICHIERS_KIT[id]) return refus('Ce fichier n\'existe pas.', 'Retourne à la liste de tes kits.', 404);
      const [prive, nom, type] = FICHIERS_KIT[id], r = await env.ASSETS.fetch(new Request('https://prive.local/kits/' + prive));
      if (!r.ok) throw new Error('fichier absent : ' + prive);
      return new Response(r.body, { headers: { 'Content-Type': type, 'Content-Disposition': `attachment; filename="${nom}"`, 'Cache-Control': 'private, no-store', 'X-Robots-Tag': 'noindex' } });
    }
    if (id === 'taches') { const T = await lireJson(env, id); return page(T.nom, rendreTaches(T, s.email), { droite: '<a href="/espace/">Mes kits</a>', email: s.email, css: cssTaches(s.email) }); }
    const [K, C] = await Promise.all([lireJson(env, id), lireJson(env, 'commun')]);
    return page(K.nom, rendreKit(K, C, s.email), { droite: '<a href="/espace/">Mes kits</a>', email: s.email });
  } catch (e) {
    const { alerte } = await import('./veille.js'); await alerte(env, 'espace', e.message);
    return page('Petit souci', `<h1>Petit souci</h1><p class="intro">La page n'a pas pu s'ouvrir. Réessaie dans quelques minutes. Si ça dure, écris à <a href="mailto:${RENAUD}">${RENAUD}</a>.</p>`, { statut: 500 });
  }
}

// ménage du matin : liens et sessions périmés, traces d'ouverture de plus de 90 jours
export async function menage(env) {
  if (!env.DB) return;
  const t = maintenant();
  await env.DB.batch([env.DB.prepare('DELETE FROM liens WHERE expire < ?').bind(t - 30 * J), env.DB.prepare('DELETE FROM sessions WHERE expire < ?').bind(t),
    env.DB.prepare('DELETE FROM demandes WHERE le < ?').bind(t - J), env.DB.prepare('DELETE FROM ouvertures WHERE le < ?').bind(t - 90 * J)]);
}

// ───────── après un achat : livraison tout de suite, puis J+2, J+5, J+10
export function textesKit(etape, p, x) {
  const salut = `Salut ${esc(p || 'à toi')},`;
  const stopL = x.stop ? [`<small>Tu reçois cet email parce que tu as accepté les conseils au moment de ton achat. <a href="${esc(x.stop)}">Ne plus les recevoir</a></small>`] : [];
  const pluriel = x.kits.length > 1;
  switch (etape) {
    case 'livraison': return [pluriel ? 'Tes kits sont prêts' : `Ton kit « ${KITS[x.kits[0]]} » est prêt`, [salut, pluriel ? 'Merci pour ton achat. Tes kits t\'attendent ici :' : 'Merci pour ton achat. Ton kit t\'attend ici :',
      `<a href="${x.lien}">Ouvrir ${pluriel ? 'mes kits' : 'mon kit'}</a>`, 'Commence par la fiche 1. Cinq minutes, avec l\'assistant que tu as déjà.',
      `Ce lien est personnel et dure 7 jours. Ensuite, tu en demandes un nouveau quand tu veux : <a href="${LAB}/kits/retrouver/">retrouver mes kits</a>`,
      x.renonciation ? 'Au moment de l\'achat, tu as demandé à recevoir ton kit tout de suite et reconnu que tu perdais ainsi ton droit de rétractation de 14 jours (article L221-28, 13° du Code de la consommation).' : '',
      `Les conditions de vente : <a href="${LAB}/cgv/">lab.isaxio.com/cgv</a>. Ta facture arrive dans un email à part, envoyé par Stripe.`, 'Un passage coince ? Réponds à cet email, c\'est moi qui lis.', 'Renaud'].filter(Boolean)];
    case 'j2': return ['Tu as testé ta première fiche ?', [salut, 'Tu as essayé une fiche ? Si la réponse de l\'IA t\'a déçu, c\'est normal. La première est souvent moyenne.',
      'Ne recommence pas à zéro. Réponds-lui : « Dis-moi ce que je dois vérifier dans ta réponse, et où le vérifier. »', x.kits.includes('taches') ? 'Tu trouveras d\'autres relances dans la carte mémo, à la fin du kit.' : 'C\'est une des 5 relances de ta carte mémo. Les quatre autres sont au début du kit.',
      'Dis-moi sur quoi tu bloques, je te réponds.', 'Renaud']];
    case 'j5': return ['Une heure ensemble, un mercredi midi ?', [salut, 'Avec le kit, tu avances seul. Si tu as envie de pratiquer avec quelqu\'un à côté, il y a le cours du mercredi midi.',
      'Une heure en visio, en petit groupe. Tu poses tes questions, je montre en direct. 29 €.', `<a href="${LAB}/ia-au-quotidien/">Choisir mon mercredi</a>`, 'Et si le kit te suffit, c\'est très bien aussi.', 'Renaud', ...stopL]];
    case 'j10': return ['Pour continuer sans te forcer', [salut, 'Deux façons de garder le rythme.',
      'La lettre du jeudi : une grande question sur l\'IA, des faits vérifiés, et un réflexe à tester le soir même. C\'est gratuit. <a href="https://isaxiolab.substack.com/subscribe?utm_source=lab&utm_medium=kit">Je m\'abonne</a>'.replace('&utm_medium', '&amp;utm_medium'),
      `Le Cercle Isaxio, notre rendez-vous mensuel, ouvrira plus tard. Tu peux déjà rejoindre la liste des fondateurs, sans rien payer : <a href="${LAB}/cercle/">voir le Cercle</a>`, 'Renaud', ...stopL]];
  }
}

// kits compris dans le programme 4 semaines
export async function offrirKits(env, s, { email, prenom }) {
  if (!env.DB) throw new Error('base D1 absente');
  await enregistrerAchat(env, s.id, email, 'kits-programme', '');
  const lien = await creerLienMagique(env, email, { graine: s.id, duree: 7 * J });
  const paras = [`Salut ${esc(prenom || 'à toi')},`, 'Tous les kits sont compris dans ton programme. Tu peux déjà les ouvrir :', `<a href="${lien}">Ouvrir mes kits</a>`,
    `Ce lien est personnel et dure 7 jours. Ensuite, tu en demandes un nouveau ici : <a href="${LAB}/kits/retrouver/">retrouver mes kits</a>`, 'Pas besoin de tout lire avant le premier live. Commence par une fiche qui te sert cette semaine.', 'Renaud'];
  await resend(env, 'POST', '/emails', { from: DE, to: [email], reply_to: RENAUD, subject: 'Tes kits sont compris dans le programme', html: emailHtml(paras), text: emailTexte(paras) }, s.id + '-kits-programme');
}

export async function livrerKits(env, produit, s, client) {
  if (!env.DB) throw new Error('base D1 absente : kit payé, pas livré');
  const kits = PRODUITS[produit], ref = String(s.client_reference_id || ''), m = ref.match(/^renonciation-(\d+)(-conseils)?$/);
  const { email, prenom, nom } = client, conseils = !!(m && m[2]);
  await enregistrerAchat(env, s.id, email, produit, m ? m[1] : '');
  const lien = await creerLienMagique(env, email, { graine: s.id, duree: 7 * J });
  const envoyer = async (a, [sujet, paras], cle, quand) => {
    const c = { from: DE, to: [a], reply_to: RENAUD, subject: sujet, html: emailHtml(paras), text: emailTexte(paras) };
    if (quand) c.scheduled_at = quand;
    const r = await resend(env, 'POST', '/emails', c, cle);
    try { return (await r.json()).id || null; } catch { return null; }
  };
  await envoyer(email, textesKit('livraison', prenom, { kits, lien, renonciation: !!m }), s.id + '-kit');
  // l'heure part du paiement (s.created), pas de l'heure du serveur : un renvoi de Stripe donne le même email
  const quand = (jours) => new Date(((s.created || maintenant()) + jours * J) * 1000).toISOString();
  const promo = [];
  await envoyer(email, textesKit('j2', prenom, { kits }), s.id + '-kit-j2', quand(2));
  if (conseils) {
    const stop = await lienStop(env, email);
    if (!client.achats.some((a) => ['cours', 'programme'].includes(a))) promo.push(await envoyer(email, textesKit('j5', prenom, { kits, stop }), s.id + '-kit-j5', quand(5)));
    promo.push(await envoyer(email, textesKit('j10', prenom, { kits, stop }), s.id + '-kit-j10', quand(10)));
  }
  await envoyer(RENAUD, [`[Lab] ${produit} : ${nom || email}`, [`Achat : ${produit}`, `Client : ${esc(nom)} &lt;${esc(email)}&gt;`, `Montant : ${((s.amount_total || 0) / 100).toFixed(2).replace('.', ',')} €`, `Paiement Stripe : ${esc(s.id)}`,
    m ? 'Livré automatiquement. Renonciation au droit de rétractation enregistrée.' : 'Livré automatiquement. Attention : la renonciation au droit de rétractation n\'a pas été transmise (achat sans passer par la page du kit). Ce client garde 14 jours pour se rétracter.']], s.id + '-kit-alerte');
  return { conseils, promo: promo.filter(Boolean) };
}
