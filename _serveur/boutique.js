// Isaxio Lab · la boutique côté serveur (brief boutique du 21/12/2026, §5).
// /stripe : Stripe prévient d'un paiement réussi (webhook). On vérifie la signature, puis selon le produit :
//   guide  → email avec un lien de téléchargement personnel valable 7 jours
//   kit    → email de confirmation de précommande, contact marqué KIT_PARENTS=precommande
//   cadeau → email à l'acheteur + alerte à Renaud (il envoie la carte sous 24 h)
// /telecharger : sert le PDF payant seulement avec un jeton valide et non expiré. Les PDF sont des fichiers privés du Worker
// (dossier _serveur/prive/, jamais publiés sur le site, jamais dans le dépôt), lus par le binding ASSETS.
// Secrets (côté Cloudflare, jamais dans le dépôt) : RESEND_API_KEY, STRIPE_WEBHOOK_SECRET, LIENS_SECRET.
// Variables (wrangler.toml) : LIEN_GUIDE, LIEN_KIT, LIEN_CADEAU, LIEN_COURS, LIEN_PROGRAMME, LIEN_COACHING, LIEN_PACK, LIEN_PASSAGE = identifiants plink_… des liens de paiement Stripe.
// Cours, programme, coaching, pack et passage au pack : voir achats.js (brief du 22/12/2026).

import { alerte } from './veille.js';
import { suiteAchat } from './achats.js';
import { livrerKits, offrirKits, PRODUITS } from './espace.js';
const BASE = 'https://lab-isaxio-formulaires.isaxio.workers.dev';
const DE = 'Renaud · Isaxio Lab <renaud@isaxio.com>';
const RENAUD = 'renaud@isaxio.com';
export const FICHIERS = { guide: 'guide-ia-petite-entreprise.pdf', kit: 'kit-proteger-tes-parents.pdf' };
const NOMS_FICHIERS = { guide: "L'IA pour ta petite entreprise - Isaxio Lab.pdf", kit: 'Proteger tes parents - Isaxio Lab.pdf' };
const SEPT_JOURS = 7 * 24 * 3600;

// ───────── outils
const enc = new TextEncoder();
const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
const b64url = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
async function hmac(secret, texte) {
  const k = await crypto.subtle.importKey('raw', enc.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return crypto.subtle.sign('HMAC', k, enc.encode(texte));
}
function egal(a, b) { // comparaison à temps constant
  if (a.length !== b.length) return false;
  let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}
const esc = (s) => String(s || '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// ───────── lien de téléchargement personnel
export async function creerLien(secret, f, maintenant = Math.floor(Date.now() / 1000)) {
  const x = maintenant + SEPT_JOURS;
  const s = b64url(await hmac(secret, f + '.' + x));
  return `${BASE}/telecharger?f=${f}&x=${x}&s=${s}`;
}

export async function telecharger(req, env) {
  const u = new URL(req.url), f = u.searchParams.get('f'), x = Number(u.searchParams.get('x')), s = u.searchParams.get('s') || '';
  if (req.method !== 'GET' || !FICHIERS[f] || !x || !env.LIENS_SECRET) return page(404, 'Ce lien ne marche pas.', 'Vérifie que tu as bien copié tout le lien de ton email.');
  const attendu = b64url(await hmac(env.LIENS_SECRET, f + '.' + x));
  if (!egal(s, attendu)) return page(403, 'Ce lien ne marche pas.', 'Vérifie que tu as bien copié tout le lien de ton email.');
  if (Math.floor(Date.now() / 1000) > x) return page(410, 'Ce lien a expiré.', 'Les liens de téléchargement marchent 7 jours. Réponds à ton email de confirmation et Renaud t\'en renvoie un.');
  const r = await env.ASSETS.fetch(new Request('https://prive.local/' + FICHIERS[f]));
  if (!r.ok) return page(503, 'Le fichier n\'est pas encore prêt.', 'Réponds à ton email de confirmation, Renaud te l\'envoie.');
  return new Response(r.body, { headers: {
    'Content-Type': 'application/pdf', 'Content-Disposition': `attachment; filename*=UTF-8''${encodeURIComponent(NOMS_FICHIERS[f])}`,
    'Cache-Control': 'private, no-store', 'X-Robots-Tag': 'noindex', 'Referrer-Policy': 'no-referrer',
  } });
}

function page(statut, titre, texte) {
  return new Response(`<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>${esc(titre)} · Isaxio Lab</title></head>
<body style="font-family:Arial,sans-serif;background:#efe9df;color:#1a1612;max-width:560px;margin:12vh auto;padding:0 20px;line-height:1.55"><h1 style="font-size:28px">${esc(titre)}</h1><p>${esc(texte)}</p><p><a href="mailto:${RENAUD}" style="color:#b6271f">${RENAUD}</a> · <a href="https://lab.isaxio.com/" style="color:#b6271f">lab.isaxio.com</a></p></body></html>`,
    { status: statut, headers: { 'Content-Type': 'text/html; charset=utf-8', 'X-Robots-Tag': 'noindex' } });
}

// ───────── webhook Stripe
export async function verifierStripe(corps, entete, secret, maintenant = Math.floor(Date.now() / 1000)) {
  if (!entete || !secret) return false;
  const parts = entete.split(',').map((p) => p.split('='));
  const t = Number((parts.find(([k]) => k === 't') || [])[1]);
  const v1 = parts.filter(([k]) => k === 'v1').map(([, v]) => v);
  if (!t || !v1.length || Math.abs(maintenant - t) > 300) return false;
  const attendu = hex(await hmac(secret, t + '.' + corps));
  return v1.some((v) => egal(v, attendu));
}

export function produit(session, env) {
  const lien = session.payment_link;
  const par_lien = { LIEN_GUIDE: 'guide', LIEN_KIT: 'kit', LIEN_CADEAU: 'cadeau', LIEN_COURS: 'cours', LIEN_COURS_ANCIEN: 'cours', LIEN_PROGRAMME: 'programme',
    LIEN_COACHING: 'coaching', LIEN_PACK: 'pack', LIEN_PASSAGE: 'passage',
    LIEN_KIT_PAPIERS: 'kit-papiers', LIEN_KIT_DEVOIRS: 'kit-devoirs', LIEN_KIT_BUDGET: 'kit-budget', LIEN_PACK_KITS: 'pack-kits', LIEN_KIT_TACHES: 'kit-taches', LIEN_KIT_TACHES_SUITE: 'kit-taches' };
  for (const [v, t] of Object.entries(par_lien)) if (lien && env[v] && lien === env[v]) return t;
  // tant que les identifiants ne sont pas renseignés : la date du mercredi, puis le montant
  if (/^mercredi-\d{4}-\d{2}-\d{2}$/.test(String(session.client_reference_id || ''))) return 'cours';
  const aBeneficiaire = (session.custom_fields || []).some((c) => c.key === 'beneficiaire' || /pr[ée]nom/i.test(c.label?.custom || ''));
  if (session.amount_total === 9900) return aBeneficiaire ? 'cadeau' : 'coaching';
  // les kits ne se reconnaissent jamais au montant : deux kits ont le même prix (14 €)
  return { 2900: 'cours', 29700: 'programme', 24900: 'pack', 15000: 'passage' }[session.amount_total] || null;
}
const SUITES = ['cours', 'programme', 'coaching', 'pack', 'passage'];

async function api(env, methode, chemin, corps, cle) {
  const h = { Authorization: 'Bearer ' + env.RESEND_API_KEY, 'Content-Type': 'application/json' };
  if (cle) h['Idempotency-Key'] = cle; // Stripe peut renvoyer le même événement : Resend n'envoie qu'une fois
  const r = await fetch((env.RESEND_URL || 'https://api.resend.com') + chemin, { method: methode, headers: h, body: corps ? JSON.stringify(corps) : undefined });
  if (!r.ok && r.status !== 404) throw new Error(chemin + ' ' + r.status);
  return r;
}

const html = (paras) => '<div style="font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.55;color:#1a1612;max-width:560px">' + paras.map((p) => `<p>${p}</p>`).join('') + '</div>';
const texte = (paras) => paras.map((p) => p.replace(/<br>/g, '\n').replace(/<a href="([^"]+)">[^<]*<\/a>/g, '$1').replace(/<[^>]+>/g, '')).join('\n\n');
async function envoyer(env, a, sujet, paras, cle) {
  await api(env, 'POST', '/emails', { from: DE, to: [a], reply_to: RENAUD, subject: sujet, html: html(paras), text: texte(paras) }, cle);
}

export function emails(type, prenom, lien, extra = {}) {
  const p = esc(prenom || 'à toi');
  const sign = 'Renaud et Karim, Isaxio Lab';
  if (type === 'guide') return ['Ton guide « L\'IA pour ta petite entreprise »', [
    `Salut ${p},`, 'Merci pour ton achat. Voilà ton guide :', `<a href="${lien}">Télécharger le guide (PDF)</a>`,
    'Le lien marche pendant 7 jours. Télécharge le PDF et garde-le, il est à toi.',
    'Tu as demandé à recevoir le guide tout de suite et reconnu que tu perdais ton droit de rétractation.',
    'Une question sur ton paiement ? Réponds simplement à cet email.',
    'Si un passage coince, réponds à cet email. C\'est Renaud qui lit.', sign]];
  if (type === 'kit') return ['Ta précommande du kit « Protéger tes parents »', [
    `Salut ${p},`, 'Merci, ta précommande est enregistrée.',
    'Le kit sort le vendredi 19 février 2027. Tu le reçois ce jour-là par email, avec les 3 vidéos.',
    'Ton bonus de prévente : une séance de questions-réponses en visio de 30 minutes, le mercredi 24 février 2027 à 18 h 30. Le lien arrive avec le kit.',
    'Si on ne tient pas la date du 19 février, on te rembourse en entier, sans que tu aies à le demander. Et tu peux changer d\'avis pendant 14 jours après ton achat : réponds simplement à cet email.',
    'Une question sur ton paiement ? Réponds simplement à cet email.', sign]];
  if (type === 'cadeau') return ['Ta carte cadeau « Offre l\'IA à tes parents »', [
    `Salut ${p},`, 'Merci pour ce cadeau.',
    `Renaud t'envoie la carte sous 24 h, par email${extra.beneficiaire ? ', au prénom de ' + esc(extra.beneficiaire) : ''}. Tu pourras l'imprimer ou la transférer.`,
    'Une question sur ton paiement ? Réponds simplement à cet email.',
    'Une question ? Réponds simplement à cet email.', sign]];
}

export async function stripe(req, env) {
  if (req.method !== 'POST') return new Response('', { status: 405 });
  const corps = await req.text();
  if (!(await verifierStripe(corps, req.headers.get('Stripe-Signature'), env.STRIPE_WEBHOOK_SECRET))) return new Response('Signature refusée', { status: 400 });
  const ev = JSON.parse(corps);
  if (!['checkout.session.completed', 'checkout.session.async_payment_succeeded'].includes(ev.type)) return new Response('ignoré', { status: 200 });
  const s = ev.data.object;
  if (s.payment_status !== 'paid') return new Response('pas encore payé', { status: 200 });
  const type = produit(s, env);
  const d = s.customer_details || {};
  const email = String(d.email || '').toLowerCase(), nom = String(d.name || '').trim(), prenom = nom.split(/\s+/)[0] || '';
  if (!type || !email) { // argent encaissé, rien à livrer : Renaud doit le savoir
    await alerte(env, 'paiement non reconnu ' + String(s.id).slice(-8), `produit ou email inconnu, rien n'a été livré, ${(s.amount_total || 0) / 100} €, ${s.id}, lien ${s.payment_link || 'aucun'}`);
    return new Response('produit ou email inconnu', { status: 200 });
  }
  const champ = (cle) => ((s.custom_fields || []).find((c) => c.key === cle || /pr[ée]nom/i.test(c.label?.custom || '')) || {}).text?.value || '';
  const beneficiaire = type === 'cadeau' ? champ('beneficiaire') : '';
  const optin = s.consent?.promotions === 'opt_in';
  try {
    if (PRODUITS[type]) { // kits (brief du 24/12/2026) : espace privé, lien magique, emails J0, J+2, J+5, J+10 dans espace.js
      const r = await api(env, 'GET', '/contacts/' + encodeURIComponent(email));
      const pr = r.status === 404 ? {} : ((await r.json()).properties || {});
      const val = (k) => { const x = pr[k]; return String((x && typeof x === 'object' ? x.value : x) || ''); };
      const achats = val('ACHATS').split(',').filter(Boolean);
      const res = await livrerKits(env, type, s, { email, prenom, nom, achats });
      const props = { ACHAT: type, ACHAT_DATE: new Date().toISOString().slice(0, 10), ACHATS: [...new Set([...achats, type])].join(','),
        PROMO_IDS: [...new Set([...val('PROMO_IDS').split(',').filter(Boolean), ...res.promo])].join(',') };
      if (r.status !== 404) await api(env, 'PATCH', '/contacts/' + encodeURIComponent(email), { properties: props });
      else await api(env, 'POST', '/contacts', { email, first_name: prenom, unsubscribed: !res.conseils, properties: { PRENOM: prenom, SOURCE: 'achat', ...props } });
      if (res.conseils && env.SEGMENT_INSCRITS) await api(env, 'POST', '/contacts/' + encodeURIComponent(email) + '/segments/' + env.SEGMENT_INSCRITS).catch(() => {});
      return new Response('ok', { status: 200 });
    }
    // le programme comprend tous les kits : même espace privé. Un souci ici ne doit pas bloquer l'email de bienvenue.
    if (type === 'programme') await offrirKits(env, s, { email, prenom }).catch((e) => alerte(env, 'espace', 'kits du programme non ouverts, ' + s.id + ' : ' + e.message));
    if (SUITES.includes(type)) { // offres du tunnel (brief du 22/12/2026) : emails d'achat et suivis dans achats.js
      const r = await api(env, 'GET', '/contacts/' + encodeURIComponent(email));
      const pr = r.status === 404 ? {} : ((await r.json()).properties || {});
      const val = (k) => { const x = pr[k]; return String((x && typeof x === 'object' ? x.value : x) || ''); };
      const achats = val('ACHATS').split(',').filter(Boolean);
      const planifies = val('PLANIFIES').split(',').filter(Boolean);
      const res = await suiteAchat(env, type, s, { email, prenom, nom, achats, promo: val('PROMO_IDS'), planifies, coursDate: val('COURS_DATE') });
      const props = { ACHAT: type, ACHAT_DATE: new Date().toISOString().slice(0, 10), ACHATS: [...new Set([...achats, type])].join(','),
        PROMO_IDS: type === 'programme' ? '' : [...val('PROMO_IDS').split(',').filter(Boolean), ...res.promo].join(','),
        PLANIFIES: [...planifies, ...res.planifies].join(',') };
      if (res.coursDate) props.COURS_DATE = res.coursDate;
      if (r.status !== 404) await api(env, 'PATCH', '/contacts/' + encodeURIComponent(email), { properties: props });
      else await api(env, 'POST', '/contacts', { email, first_name: prenom, unsubscribed: !optin, properties: { PRENOM: prenom, SOURCE: 'achat', ...props } });
      if (optin && r.status === 404) await api(env, 'POST', '/events/send', { event: 'lab.boutique.optin', email, payload: { produit: type } }, s.id + '-optin');
      if (optin && env.SEGMENT_INSCRITS) await api(env, 'POST', '/contacts/' + encodeURIComponent(email) + '/segments/' + env.SEGMENT_INSCRITS).catch(() => {});
      return new Response('ok', { status: 200 });
    }
    // 1. l'email lié à l'achat
    const lien = type === 'guide' ? await creerLien(env.LIENS_SECRET, 'guide') : '';
    const [sujet, paras] = emails(type, prenom, lien, { beneficiaire });
    await envoyer(env, email, sujet, paras, s.id + '-achat');
    if (type === 'cadeau') {
      await envoyer(env, RENAUD, `[Boutique] Carte cadeau à envoyer : ${nom || email}`, [
        'Une carte cadeau vient d\'être payée. À envoyer sous 24 h.',
        `Acheteur : ${esc(nom)} &lt;${esc(email)}&gt;`, `Pour : ${esc(beneficiaire) || '(prénom non renseigné)'}`,
        `Montant : ${(s.amount_total / 100).toFixed(2).replace('.', ',')} €`, `Paiement Stripe : ${esc(s.id)}`], s.id + '-alerte');
    }
    // 2. le contact dans Resend, sans écraser sa source s'il existe déjà
    const props = { ACHAT: type, ACHAT_DATE: new Date().toISOString().slice(0, 10) };
    if (type === 'kit') props.KIT_PARENTS = 'precommande';
    const existe = (await api(env, 'GET', '/contacts/' + encodeURIComponent(email))).status !== 404;
    if (existe) await api(env, 'PATCH', '/contacts/' + encodeURIComponent(email), { properties: props });
    else await api(env, 'POST', '/contacts', { email, first_name: prenom, unsubscribed: !optin, properties: { PRENOM: prenom, SOURCE: 'boutique', ...props } });
    // 3. la séquence de bienvenue seulement si la personne a accepté les emails dans Stripe
    if (optin) await api(env, 'POST', '/events/send', { event: 'lab.boutique.optin', email, payload: { produit: type } }, s.id + '-optin');
  } catch (e) {
    await alerte(env, 'paiement', e.message);
    return new Response('erreur ' + e.message, { status: 500 }); // Stripe réessaiera, et les clés d'idempotence évitent les doublons
  }
  return new Response('ok', { status: 200 });
}
