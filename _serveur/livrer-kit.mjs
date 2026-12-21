// Livraison du kit « Protéger tes parents » le vendredi 19 février 2027 (brief boutique, §5.2).
// Ne part JAMAIS tout seul : c'est Renaud qui le lance, d'abord en test sur sa propre adresse.
//   node _serveur/livrer-kit.mjs --liste            → combien de précommandes, sans rien envoyer
//   node _serveur/livrer-kit.mjs --test             → envoie l'email du kit à renaud@isaxio.com seulement
//   node _serveur/livrer-kit.mjs --envoyer          → envoie à toutes les précommandes, après avoir tapé OUI
// Lit la clé Resend dans ~/.config/isaxio/resend.env et LIENS_SECRET (le même que celui du Worker) dans ~/.config/isaxio/liens.env.
// Après chaque envoi réussi, la propriété KIT_PARENTS du contact passe de « precommande » à « livre » : relancer ne renvoie pas.
import { readFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { createInterface } from 'node:readline/promises';
import { creerLien } from './boutique.js';

// ── À compléter avant le 19/02 (le script refuse d'envoyer pour de vrai tant qu'un champ est vide)
const VIDEOS = ['', '', ''];          // liens des 3 vidéos
const VISIO = '';                      // lien de la visio du mercredi 24/02/2027 à 18 h 30
const PARAGRAPHE_RETRACTATION = '';   // texte validé par l'avocat (A-VALIDER, boutique)

const mode = process.argv[2];
if (!['--liste', '--test', '--envoyer'].includes(mode)) { console.log('Usage : --liste | --test | --envoyer'); process.exit(1); }
const cle = (process.env.RESEND_API_KEY || readFileSync(homedir() + '/.config/isaxio/resend.env', 'utf8').match(/RESEND_API_KEY=(\S+)/)?.[1] || '').trim();
const secret = (process.env.LIENS_SECRET || (() => { try { return readFileSync(homedir() + '/.config/isaxio/liens.env', 'utf8').match(/LIENS_SECRET=(\S+)/)?.[1]; } catch { return ''; } })() || '').trim();
if (!cle) { console.error('Clé Resend introuvable.'); process.exit(1); }
const H = { Authorization: 'Bearer ' + cle, 'Content-Type': 'application/json' };
const pause = (ms) => new Promise((r) => setTimeout(r, ms));

async function precommandes() {
  const liste = []; let apres = '';
  for (;;) {
    const r = await (await fetch('https://api.resend.com/contacts?limit=100' + (apres ? '&after=' + apres : ''), { headers: H })).json();
    for (const c of r.data || []) {
      const d = await (await fetch('https://api.resend.com/contacts/' + c.id, { headers: H })).json();
      // les désinscrits des emails d'information reçoivent quand même le kit : ils l'ont payé
      const pr = d.properties || {}, v = (x) => (x && typeof x === 'object' ? x.value : x); // Resend rend { value, type }
      if (v(pr.KIT_PARENTS) === 'precommande') liste.push({ id: c.id, email: d.email, prenom: d.first_name || v(pr.PRENOM) || '' });
      await pause(220);
    }
    if (!r.has_more || !r.data?.length) break;
    apres = r.data[r.data.length - 1].id;
  }
  return liste;
}

async function email(a, prenom) {
  const lien = await creerLien(secret, 'kit');
  const p = [`Salut ${prenom || 'à toi'},`, 'Le kit « Protéger tes parents » est sorti. Le voilà :',
    `<a href="${lien}">Télécharger le kit (PDF)</a> (le lien marche 7 jours, garde le PDF, il est à toi)`,
    ...VIDEOS.map((v, i) => `<a href="${v}">Vidéo ${i + 1}</a>`),
    `Ton bonus de prévente : la séance de questions-réponses en visio, mercredi 24 février à 18 h 30. <a href="${VISIO}">Le lien de la visio</a>`,
    PARAGRAPHE_RETRACTATION, 'Une question ? Réponds simplement à cet email.', 'Renaud et Karim, Isaxio Lab'].filter(Boolean);
  const r = await fetch('https://api.resend.com/emails', { method: 'POST', headers: { ...H, 'Idempotency-Key': 'kit-parents-' + a + (mode === '--test' ? '-' + Date.now() : '') },
    body: JSON.stringify({ from: 'Renaud · Isaxio Lab <renaud@isaxio.com>', to: [a], reply_to: 'renaud@isaxio.com', subject: 'Ton kit « Protéger tes parents » est là',
      html: '<div style="font-family:Arial,sans-serif;font-size:16px;line-height:1.55;max-width:560px">' + p.map((x) => `<p>${x}</p>`).join('') + '</div>' }) });
  if (!r.ok) throw new Error(a + ' : ' + r.status + ' ' + (await r.text()));
}

const liste = await precommandes();
console.log(`${liste.length} précommande(s) à livrer.`);
if (mode === '--liste') process.exit(0);
if (!secret) { console.error('Il manque LIENS_SECRET (le même que celui du Worker).'); process.exit(1); }
if (mode === '--test') { await email('renaud@isaxio.com', 'Renaud'); console.log('Email de test envoyé à renaud@isaxio.com. Vérifie le lien, les vidéos et la visio.'); process.exit(0); }
const manque = [!VIDEOS.every(Boolean) && 'les 3 liens vidéo', !VISIO && 'le lien de la visio', !PARAGRAPHE_RETRACTATION && 'le paragraphe de rétractation validé'].filter(Boolean);
if (manque.length) { console.error('Envoi réel refusé, il manque : ' + manque.join(', ') + '.'); process.exit(1); }
const rl = createInterface({ input: process.stdin, output: process.stdout });
if ((await rl.question(`Envoyer le kit à ${liste.length} personne(s) ? Tape OUI : `)).trim() !== 'OUI') { console.log('Rien envoyé.'); process.exit(0); }
rl.close();
let n = 0;
for (const c of liste) {
  try {
    await email(c.email, c.prenom);
    await fetch('https://api.resend.com/contacts/' + c.id, { method: 'PATCH', headers: H, body: JSON.stringify({ properties: { KIT_PARENTS: 'livre' } }) });
    n++; console.log('livré :', c.email);
  } catch (e) { console.error('ÉCHEC', e.message); }
  await pause(600);
}
console.log(`${n}/${liste.length} livré(s). Relancer le script ne renvoie qu'aux précommandes pas encore livrées.`);
