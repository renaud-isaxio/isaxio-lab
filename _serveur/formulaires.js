// Isaxio Lab · fonction serveur des formulaires (brief du 21/12/2026, §8.2).
// Reçoit les formulaires de lab.isaxio.com, crée ou met à jour le contact dans Resend, puis déclenche la séquence de bienvenue.
// Écrite pour Cloudflare Workers (export default { fetch }). Pour une Supabase Edge Function, remplacer la dernière ligne
// par Deno.serve((req) => traiter(req, Deno.env.toObject())).
// Secret à poser côté hébergeur (jamais dans le dépôt) : RESEND_API_KEY.
// Aucune donnée n'est gardée ici : pas de base, pas de journal contenant les emails.

const ORIGINE = 'https://lab.isaxio.com';
const SITE = 'https://lab.isaxio.com/media/ressources/';
const SOURCES = ['quiz', 'kits', 'kits-fiche', 'gratuit-donnees', 'gratuit-voix', 'gratuit-jouet', 'gratuit-charte', 'cercle', 'atelier',
  'gratuit-guide', 'famille-cycle', 'famille-webinaire']; // entrée « famille » (27/12/2026) : à déployer avant de passer formulaires_branches à true dans _content/famille.json
const FORMULES = { essentiel: 'Essentiel', pro: 'Pro' }; // le Cercle Isaxio (liste d'attente des membres fondateurs)
const PROFILS = { inquiet: "L'inquiet", curieux: 'Le curieux', deborde: 'Le débordé', accro: "L'accro" };
const KITS = { parents: 'Protéger tes parents', entretien: 'CV, LinkedIn et entretien sans mentir', mails: 'Boîte mail zen', artisans: "L'IA pour les artisans et le bâtiment",
  coachs: "L'IA pour les coachs, formateurs et consultants", immobilier: "L'IA pour les agents immobiliers" }; // les kits à venir (liste d'attente)
const EVENEMENT = 'lab.inscription'; // nom de l'événement qui déclenche l'automatisation « Bienvenue » dans Resend

// limite simple : 5 envois par adresse IP et par heure, par instance (suffisant contre un robot bête, sans rien stocker)
const vus = new Map();
function tropDEnvois(ip) {
  const t = Date.now(), l = (vus.get(ip) || []).filter((x) => t - x < 3600e3);
  l.push(t); vus.set(ip, l);
  if (vus.size > 5000) vus.clear();
  return l.length > 5;
}

// ce que l'email 1 envoie, selon la source
function ressource(d) {
  switch (d.source) {
    case 'quiz': return { lien: SITE + 'fiche-profil-' + d.profil + '.pdf', nom: 'ta fiche « ' + (PROFILS[d.profil] || 'profil') + ' »' };
    case 'gratuit-donnees': return { lien: SITE + 'checklist-donnees.pdf', nom: 'la checklist « tes données »' };
    case 'gratuit-voix': return { lien: SITE + 'checklist-voix.pdf', nom: 'les 5 réflexes contre la voix clonée' };
    case 'gratuit-jouet': return { lien: SITE + 'checklist-jouet.pdf', nom: 'la checklist jouet' };
    case 'gratuit-charte': return { lien: SITE + 'charte-ia-equipe-modele.pdf', nom: "le modèle de charte d'équipe" };
    case 'gratuit-guide': return { lien: SITE + 'guide-ia-apres-60-ans.pdf', nom: 'le guide « L\'IA après 60 ans »' };
    case 'famille-cycle': return { lien: 'https://lab.isaxio.com/famille/cycle/', nom: 'ta place sur la liste du cycle « L\'IA en famille »' };
    case 'famille-webinaire': return { lien: 'https://lab.isaxio.com/famille/webinaire/', nom: 'ta place sur la liste du webinaire gratuit « L\'IA en famille »' };
    case 'atelier': return { lien: 'https://lab.isaxio.com/atelier/', nom: "ta place sur la liste de l'atelier gratuit" };
    case 'cercle': return { lien: 'https://lab.isaxio.com/cercle/', nom: 'ta place sur la liste des membres fondateurs du Cercle Isaxio (' + (FORMULES[d.formule] || 'formule à choisir') + ')' };
    case 'kits-fiche': return { lien: 'https://lab.isaxio.com/kits/fiche-offerte/', nom: 'ta fiche gratuite « Écrire un mail délicat »' };
    case 'kits': return { lien: 'https://lab.isaxio.com/kits/', nom: KITS[d.kit] ? 'ta place sur la liste d\'attente du kit « ' + KITS[d.kit] + ' »' : 'ta place sur la liste d\'attente des kits' };
  }
}

function reponse(corps, statut, origine) {
  return new Response(statut === 204 ? null : JSON.stringify(corps), {
    status: statut,
    headers: { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': origine, 'Access-Control-Allow-Methods': 'POST', 'Access-Control-Allow-Headers': 'Content-Type', 'Vary': 'Origin' },
  });
}

async function resend(chemin, cle, corps) {
  const r = await fetch('https://api.resend.com' + chemin, { method: 'POST', headers: { Authorization: 'Bearer ' + cle, 'Content-Type': 'application/json' }, body: JSON.stringify(corps) });
  if (!r.ok) throw new Error(chemin + ' ' + r.status); // le statut seulement : jamais l'email dans un message d'erreur
  return r.json();
}

// déjà passée par un formulaire ? (INSCRIPTION n'est posée qu'ici). En cas de doute, on répond non : mieux vaut un doublon qu'une inscription perdue
async function dejaInscrit(email, cle) {
  try {
    const r = await fetch('https://api.resend.com/contacts/' + encodeURIComponent(email), { method: 'GET', headers: { Authorization: 'Bearer ' + cle } });
    if (!r.ok) return false;
    const i = ((await r.json()).properties || {}).INSCRIPTION;
    return Boolean(i && typeof i === 'object' ? i.value : i);
  } catch { return false; }
}

// la ressource seule, pour quelqu'un qui a déjà eu (ou reçoit déjà) la séquence de bienvenue
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
function emailRessource(email, prenom, res) {
  const fin = ['Une question ? Réponds simplement à cet email, c\'est Renaud qui lit.', 'Renaud et Karim, Isaxio Lab'];
  const paras = ['Salut ' + esc(prenom) + ',', 'Voilà ce que tu as demandé, ' + esc(res.nom) + ' : <a href="' + esc(res.lien) + '">' + esc(res.lien) + '</a>', ...fin];
  return {
    from: 'Renaud · Isaxio Lab <renaud@isaxio.com>', to: [email], reply_to: 'renaud@isaxio.com', subject: 'Ta ressource est là',
    html: '<div style="font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.55;color:#1a1612;max-width:560px">' + paras.map((p) => '<p>' + p + '</p>').join('') + '</div>',
    text: ['Salut ' + prenom + ',', 'Voilà ce que tu as demandé, ' + res.nom + ' : ' + res.lien, ...fin].join('\n\n'),
  };
}

// le webinaire « L'IA en famille » : confirmation tout de suite, rappel la veille à 18 h (heure de Paris).
// Le lien Meet est le secret LIEN_MEET_WEBINAIRE du Worker, jamais dans ce dépôt public. Prochaine session : changer WEBINAIRE et le secret.
export const WEBINAIRE = { debut: '2027-01-16T09:00:00Z', rappel: '2027-01-15T17:00:00Z', cle: '2027-01-16', jour: 'samedi 16 janvier', heure: '10 h' };
function emailsWebinaire(prenom, lien) {
  const W = WEBINAIRE, a = lien ? '<a href="' + esc(lien) + '">' + esc(lien) + '</a>' : '';
  const pied = 'Tu reçois cet email parce que tu t\'es inscrit(e) au webinaire sur lab.isaxio.com. Pour annuler, réponds simplement « annuler ». Bertrand Conseil, 14 rue Bausset, 75015 Paris.';
  return {
    confirmation: ['Ta place est gardée pour le ' + W.jour + ' à ' + W.heure, ['Bonjour ' + esc(prenom) + ',', 'C\'est noté, ta place au webinaire gratuit « L\'IA en famille » est gardée.',
      'Le ' + W.jour + ' 2027 à ' + W.heure + ', heure de Paris, en visio sur Google Meet.<br>' + (a ? 'Ton lien : ' + a : 'Je t\'envoie le lien avant le webinaire.'),
      'Ouvre-le cinq minutes avant. Sur un ordinateur, il s\'ouvre dans le navigateur. Tu peux garder ta caméra coupée et écrire tes questions dans le chat.',
      'Tu viens avec tes parents ? Un seul lien suffit si vous êtes devant le même écran.', 'Une question te trotte dans la tête ? Réponds à cet email, je la garde pour le jour J.', 'Renaud', pied]],
    rappel: ['C\'est demain, voici ton lien', ['Bonjour ' + esc(prenom) + ',', 'On se retrouve demain, ' + W.jour + ' à ' + W.heure + '.<br>Ton lien : ' + a,
      'Fais un essai ce soir si tu veux être tranquille : clique sur le lien et vérifie que tu entends bien le son de ton appareil.', 'Prépare aussi une question, la tienne ou celle de tes parents.', 'À demain,<br>Renaud', pied]],
  };
}
async function inscrireWebinaire(env, email, prenom, maintenant = Date.now()) {
  const lien = env.LIEN_MEET_WEBINAIRE || '', m = emailsWebinaire(prenom, lien);
  const envoyer = async ([sujet, paras], cle, quand) => {
    const html = '<div style="font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.55;color:#1a1612;max-width:560px">' + paras.map((p) => '<p>' + p + '</p>').join('') + '</div>';
    const text = paras.join('\n\n').replace(/<br>/g, '\n').replace(/<[^>]+>/g, '').replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
    // la clé d'idempotence évite un doublon si la personne s'inscrit deux fois dans la journée
    const r = await fetch('https://api.resend.com/emails', { method: 'POST', headers: { Authorization: 'Bearer ' + env.RESEND_API_KEY, 'Content-Type': 'application/json', 'Idempotency-Key': 'webinaire-' + WEBINAIRE.cle + '-' + cle + '-' + email },
      body: JSON.stringify({ from: 'Renaud · Isaxio Lab <renaud@isaxio.com>', to: [email], reply_to: 'renaud@isaxio.com', subject: sujet, html, text, ...(quand ? { scheduled_at: quand } : {}) }) });
    if (!r.ok && r.status !== 409) throw new Error('/emails webinaire ' + r.status);
  };
  await envoyer(m.confirmation, 'confirmation');
  if (!lien) await alerte(env, 'webinaire', 'LIEN_MEET_WEBINAIRE vide : une inscription est partie sans lien Meet');
  else if (maintenant < Date.parse(WEBINAIRE.rappel) - 60e3) await envoyer(m.rappel, 'rappel', WEBINAIRE.rappel);
}

export async function traiter(req, env) {
  const origine = req.headers.get('Origin') || '';
  if (origine !== ORIGINE) return new Response('Origine refusée', { status: 403 });
  if (req.method === 'OPTIONS') return reponse({}, 204, ORIGINE);
  if (req.method !== 'POST') return reponse({ ok: false }, 405, ORIGINE);
  if (tropDEnvois(req.headers.get('CF-Connecting-IP') || req.headers.get('x-forwarded-for') || '?')) return reponse({ ok: false, raison: 'trop' }, 429, ORIGINE);

  let d;
  try { d = await req.json(); } catch { return reponse({ ok: false }, 400, ORIGINE); }
  if (d.site_web) return reponse({ ok: true }, 200, ORIGINE); // champ piège rempli : un robot, on ne fait rien
  const email = String(d.email || '').trim().toLowerCase(), prenom = String(d.prenom || '').trim().slice(0, 60);
  if (!/^[^\s@]{1,64}@[^\s@]{1,190}\.[a-z]{2,}$/i.test(email) || !prenom) return reponse({ ok: false, raison: 'champs' }, 400, ORIGINE);
  if (d.consentement !== 'oui') return reponse({ ok: false, raison: 'consentement' }, 400, ORIGINE);
  if (!SOURCES.includes(d.source)) return reponse({ ok: false, raison: 'source' }, 400, ORIGINE);
  if (d.source === 'quiz' && !PROFILS[d.profil]) return reponse({ ok: false, raison: 'profil' }, 400, ORIGINE);
  if (d.source === 'cercle' && !FORMULES[d.formule]) return reponse({ ok: false, raison: 'formule' }, 400, ORIGINE);

  const res = ressource(d);
  const proprietes = {
    PRENOM: prenom, SOURCE: d.source, PROFIL: d.profil || '', COULOIR: d.couloir || '', KIT: d.kit || '', FORMULE: d.source === 'cercle' ? d.formule : '',
    INSCRIPTION: new Date().toISOString().slice(0, 10), RESSOURCE_LIEN: res.lien, RESSOURCE_NOM: res.nom, RESSOURCE_LIEN_2: res.lien2 || '',
  };
  // un champ vide n'efface pas ce qu'un formulaire précédent a enregistré (kit choisi, profil du quiz)
  for (const k of ['PROFIL', 'COULOIR', 'KIT', 'FORMULE']) if (!proprietes[k]) delete proprietes[k]; // reste vrai même si la personne remplit ensuite un autre formulaire
  try {
    const deja = await dejaInscrit(email, env.RESEND_API_KEY); // à lire avant d'écrire le contact
    await resend('/contacts', env.RESEND_API_KEY, { email, first_name: prenom, unsubscribed: false, properties: proprietes });
    if (d.source === 'famille-webinaire' && Date.now() < Date.parse(WEBINAIRE.debut)) await inscrireWebinaire(env, email, prenom); // ses propres emails, avec le lien Meet
    // la séquence de bienvenue ne part qu'une fois par personne ; ensuite, seulement la ressource demandée
    else if (deja) await resend('/emails', env.RESEND_API_KEY, emailRessource(email, prenom, res));
    else await resend('/events/send', env.RESEND_API_KEY, { event: EVENEMENT, email, payload: { source: d.source } });
    await nouvelInscrit(env, { prenom, email, source: d.source, detail: [PROFILS[d.profil], KITS[d.kit], FORMULES[d.formule]].filter(Boolean).join(', '), deja });
    if (env.SEGMENT_INSCRITS) await resend('/contacts/' + encodeURIComponent(email) + '/segments/' + env.SEGMENT_INSCRITS, env.RESEND_API_KEY, {}).catch(() => {});
  } catch (e) {
    await alerte(env, 'formulaire', `${d.source} · ${e.message}`);
    return reponse({ ok: false }, 502, ORIGINE);
  }
  return reponse({ ok: true }, 200, ORIGINE);
}

import { stripe, telecharger } from './boutique.js';
import { tacheDuMatin } from './achats.js';
import { espace, menage } from './espace.js';
import { alerte, nouvelInscrit, verifierSite, resumeDuMatin } from './veille.js';

// aiguillage : / = formulaires du site, /stripe = paiements de la boutique, /telecharger = lien personnel d'un PDF, /espace = les kits en ligne
export default {
  fetch(req, env, ctx) {
    const chemin = new URL(req.url).pathname;
    if (chemin === '/stripe') return stripe(req, env);
    if (chemin === '/telecharger') return telecharger(req, env);
    if (chemin === '/espace' || chemin.startsWith('/espace/')) return espace(req, env, ctx);
    if (chemin === '/') return traiter(req, env);
    return new Response('Introuvable', { status: 404 });
  },
  // toutes les heures : le site répond-il ? À 7 h UTC en plus : les suivis du cours et du programme (fenêtre de 30 jours de Resend) et le résumé du matin
  scheduled(ev, env, ctx) {
    if (ev.cron === '0 7 * * *') ctx.waitUntil(Promise.allSettled([tacheDuMatin(env), resumeDuMatin(env), menage(env)]));
    else ctx.waitUntil(verifierSite(env));
  },
};
