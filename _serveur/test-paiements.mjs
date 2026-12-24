// Banc d'essai des paiements (brief du 22/12/2026, §9) : simule un webhook Stripe signé pour chaque offre et regarde
// quels emails partiraient. Rien n'est envoyé : les appels à Resend et au site sont interceptés.
// Usage : node _serveur/test-paiements.mjs
import { stripe } from './boutique.js';
import { tacheDuMatin } from './achats.js';

const SECRET = 'whsec_essai_local';
const enc = new TextEncoder();
async function signe(corps, t) {
  const k = await crypto.subtle.importKey('raw', enc.encode(SECRET), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const s = await crypto.subtle.sign('HMAC', k, enc.encode(t + '.' + corps));
  return 't=' + t + ',v1=' + [...new Uint8Array(s)].map((b) => b.toString(16).padStart(2, '0')).join('');
}
const INFOS = { programme: { dates: ['2027-02-04T19:00', '2027-02-11T19:00', '2027-02-18T19:00', '2027-02-25T19:00'], duree_min: 75, bonus_fin: '2027-01-20' }, passage_pack: { lien: '', prix: 150 } };
let journal = [], contact = { status: 404, props: {} };
const faux = async (url, o = {}) => {
  if (url.includes('infos.json')) return new Response(JSON.stringify(INFOS), { status: 200 });
  const corps = o.body ? JSON.parse(o.body) : null;
  if (url.endsWith('/emails') && o.method === 'POST') { journal.push({ a: corps.to[0], sujet: corps.subject, quand: corps.scheduled_at || 'tout de suite', texte: corps.text }); return new Response(JSON.stringify({ id: 'em_' + journal.length }), { status: 200 }); }
  if (url.includes('/cancel')) { journal.push({ annule: url.split('/emails/')[1] }); return new Response('{}', { status: 200 }); }
  if (url.includes('/contacts?')) return new Response(JSON.stringify({ data: [{ id: 'c1', email: 'essai@example.com', first_name: 'Camille' }], has_more: false }), { status: 200 });
  if (url.includes('/contacts/') && o.method === 'GET') return new Response(JSON.stringify({ properties: contact.props }), { status: contact.status });
  if (url.includes('/contacts')) { journal.push({ contact: o.method, props: corps.properties }); return new Response('{}', { status: 200 }); }
  return new Response('{}', { status: 200 });
};
globalThis.fetch = faux;
const env = { RESEND_API_KEY: 'x', STRIPE_WEBHOOK_SECRET: SECRET, LIENS_SECRET: 'y', LIEN_MEET: '', LIEN_GROUPE: '', LIEN_RDV: '' };
const MAINTENANT = Date.parse('2026-12-28T10:00:00Z');
const vraiNow = Date.now; Date.now = () => MAINTENANT;

async function paiement(nom, session, avant = { status: 404, props: {} }) {
  journal = []; contact = avant;
  const ev = { type: 'checkout.session.completed', data: { object: { id: 'cs_test_' + nom, payment_status: 'paid', customer_details: { email: 'essai@example.com', name: 'Camille Test' }, consent: { promotions: 'opt_in' }, ...session } } };
  const corps = JSON.stringify(ev);
  const r = await stripe(new Request('https://x/stripe', { method: 'POST', body: corps, headers: { 'Stripe-Signature': await signe(corps, Math.floor(MAINTENANT / 1000)) } }), env);
  console.log(`\n== ${nom} → ${r.status} ${await r.text()}`);
  for (const j of journal) {
    if (j.sujet) console.log(`   email à ${j.a === 'renaud@isaxio.com' ? 'Renaud' : 'client'} · ${j.quand} · ${j.sujet}`);
    else if (j.annule) console.log('   annule', j.annule);
    else console.log('   contact', j.contact, JSON.stringify(j.props));
  }
  return journal;
}
const t = [];
t.push(await paiement('cours (ancien lien 20 €)', { amount_total: 2000, client_reference_id: 'mercredi-2027-01-06' }));
t.push(await paiement('cours, programme déjà acheté', { amount_total: 2900, client_reference_id: 'mercredi-2027-01-13' }, { status: 200, props: { ACHATS: { value: 'programme' } } }));
t.push(await paiement('programme', { amount_total: 29700 }, { status: 200, props: { ACHATS: { value: 'cours' }, PROMO_IDS: { value: 'em_2,em_3' } } }));
t.push(await paiement('coaching 99 €', { amount_total: 9900 }));
t.push(await paiement('carte cadeau 99 €', { amount_total: 9900, custom_fields: [{ key: 'beneficiaire', label: { custom: 'Prénom de la personne' }, text: { value: 'Mamie' } }] }));
t.push(await paiement('pack 249 €', { amount_total: 24900 }));
t.push(await paiement('passage au pack 150 €', { amount_total: 15000 }));
t.push(await paiement('cours 29 € (sans date transmise)', { amount_total: 2900 }));
Date.now = vraiNow;

// vérifications
const ok = (c, m) => { console.log((c ? 'ok  ' : '⚠ KO ') + m); if (!c) process.exitCode = 1; };
const sujets = (j) => j.filter((x) => x.sujet && x.a !== 'renaud@isaxio.com').map((x) => x.sujet);
ok(sujets(t[0]).length === 4 && sujets(t[0]).some((x) => x.startsWith('Demain midi')) && t[0].some((x) => x.texte && /programme/.test(x.texte) && x.sujet.startsWith('Ta fiche')), 'cours : confirmation, rappel la veille, lendemain avec le programme, rappel du bonus');
ok(sujets(t[1]).length === 3 && !t[1].some((x) => x.texte && /\/programme\//.test(x.texte) && x.a !== 'renaud@isaxio.com'), 'cours après le programme : rappel la veille, aucune relance du programme');
ok(sujets(t[2]).length === 1 && t[2].filter((x) => x.annule).length === 2, 'programme : bienvenue (rappels trop lointains laissés à la tâche du matin), relances du cours annulées');
ok(sujets(t[3])[0] === 'Ton coaching est réservé', 'coaching : confirmation et questionnaire');
ok(/carte cadeau/i.test(sujets(t[4])[0]), 'carte cadeau 99 € : reconnue grâce au prénom du bénéficiaire');
ok(sujets(t[5])[0] === 'Ton pack 3 coachings est réservé' && sujets(t[6])[0] === 'Tu passes au pack 3 coachings', 'pack et passage au pack');
ok(/cours/i.test(sujets(t[7])[0] || ''), 'cours payé sans date : toujours reconnu au montant');
const tous = t.flat().filter((x) => x.texte).map((x) => x.sujet + ' ' + x.texte).join(' ');
ok(!/[—;]/.test(tous.replace(/&[a-z]+;/g, '')) && !/patron|manifeste|OPCO/i.test(tous), 'textes : pas de tiret long, pas de point-virgule, aucun mot interdit');

// la tâche du matin rattrape les rappels du programme, sans doublon
globalThis.setTimeout = (f) => f();
journal = []; contact = { status: 200, props: { ACHATS: { value: 'cours,programme' } } };
let n1 = await tacheDuMatin(env, faux, Date.parse('2027-01-20T07:00:00Z'));
const veilles1 = journal.filter((x) => x.sujet && /Demain/.test(x.sujet)).map((x) => x.quand);
const planif = journal.find((x) => x.props && x.props.PLANIFIES)?.props.PLANIFIES || '';
journal = []; contact = { status: 200, props: { ACHATS: { value: 'cours,programme' }, PLANIFIES: { value: planif } } };
let n2 = await tacheDuMatin(env, faux, Date.parse('2027-01-30T07:00:00Z'));
const veilles2 = journal.filter((x) => x.sujet && /Demain/.test(x.sujet)).map((x) => x.quand);
console.log('\n== tâche du matin : 20/01 →', veilles1.join(', '), '| 30/01 →', veilles2.join(', '));
ok(veilles1.length === 3 && veilles2.length === 1 && veilles2[0].startsWith('2027-02-24T17:00'), 'tâche du matin : 3 rappels le 20/01, le 4e le 30/01, veille à 18 h, jamais deux fois');

// relance des inscrits, 2 jours avant chaque cours (brief refonte)
{
  const { relanceCours, texteRelance } = await import('./achats.js');
  const appels = [];
  const faux = async (url, o) => { appels.push({ url, corps: o && o.body ? JSON.parse(o.body) : null, cle: o && o.headers && o.headers['Idempotency-Key'] }); return new Response('{"id":"b_1"}', { status: 200 }); };
  const env = { RESEND_API_KEY: 're_test', SEGMENT_INSCRITS: 'seg_1' };
  const infos = { cours: { dates: ['2027-01-06', '2027-01-13'], lien: 'https://buy.stripe.com/x', prix: 29 } };
  const lundi = Date.parse('2027-01-04T07:00:00Z'), mardi = Date.parse('2027-01-05T07:00:00Z'), lundiFerme = Date.parse('2027-01-18T07:00:00Z');
  const r1 = await relanceCours(env, infos, faux, lundi);
  const r2 = await relanceCours(env, infos, faux, mardi);
  const r3 = await relanceCours(env, infos, faux, lundiFerme);
  const b = appels[0] && appels[0].corps;
  ok(r1 === '2027-01-06' && r2 === null && r3 === null && appels.length === 1, 'relance : le lundi seulement, 2 jours avant un cours ouvert, jamais un mercredi fermé');
  ok(b && b.segment_id === 'seg_1' && b.send === true && b.scheduled_at === '2027-01-04T09:00:00.000Z' && /RESEND_UNSUBSCRIBE_URL/.test(b.html) && /client_reference_id=mercredi-2027-01-06/.test(b.html) && appels[0].cle === 'relance-cours-2027-01-06',
    'relance : segment des inscrits, 10 h à Paris, lien de désinscription, paiement direct pour le bon mercredi, une seule fois');
  const [sj, pa] = texteRelance('2027-01-06', 'https://x', 29);
  const tout = sj + pa.join(' ');
  ok(!/[—;]/.test(tout.replace(/&[a-z]+;/g, '')) && !/patron/i.test(tout) && /29 €/.test(tout) && /6 janvier/.test(tout), 'relance : texte sans tiret long ni point-virgule, date et prix justes');
}

// surveillance (23/12/2026) : résumé du matin, alerte d'erreur, vérification du site
{
  const { resumeDuMatin, alerte, verifierSite } = await import('./veille.js');
  const env = { RESEND_API_KEY: 're_test', ALERTE_A: 'alertes@example.com' };
  const maint = Date.parse('2027-01-07T07:00:00Z');
  const envoyes = [];
  const faux = async (url, o = {}) => {
    const u = String(url);
    if (u.endsWith('/emails') && o.method === 'POST') { envoyes.push({ corps: JSON.parse(o.body), cle: o.headers['Idempotency-Key'] }); return new Response('{"id":"e"}', { status: 200 }); }
    if (u.includes('/contacts?')) return new Response(JSON.stringify({ has_more: false, data: [
      { id: 'c1', first_name: 'Léa', created_at: '2027-01-06 18:00:00.1+00', unsubscribed: false },
      { id: 'c2', first_name: 'Marc', created_at: '2027-01-06 09:00:00.1+00', unsubscribed: false },
      { id: 'c0', first_name: 'Ancien', created_at: '2027-01-01 09:00:00.1+00', unsubscribed: false }] }));
    if (u.endsWith('/contacts/c1')) return new Response(JSON.stringify({ properties: { SOURCE: { value: 'quiz' }, PROFIL: { value: 'curieux' } } }));
    if (u.endsWith('/contacts/c2')) return new Response(JSON.stringify({ properties: { SOURCE: { value: 'kits' }, KIT: { value: 'parents' } } }));
    if (u.includes('/emails?')) return new Response(JSON.stringify({ data: [
      { subject: '[Lab] cours : Léa Martin', created_at: '2027-01-06 20:00:00.1+00', last_event: 'delivered' },
      { subject: 'Ta ressource est là', created_at: '2027-01-06 18:00:01.1+00', last_event: 'bounced' },
      { subject: '[Lab] Erreur : formulaire', created_at: '2027-01-06 18:00:01.1+00', last_event: 'delivered' },
      { subject: '[Lab] coaching : Vieux', created_at: '2027-01-02 18:00:01.1+00', last_event: 'delivered' }] }));
    if (u.startsWith('https://lab.isaxio.com')) return new Response(u.includes('/quiz/') ? 'erreur' : 'Isaxio mercredi quiz', { status: u.includes('/quiz/') ? 404 : 200 });
    return new Response('{}', { status: 404 });
  };
  const res = await resumeDuMatin(env, faux, maint);
  const m = envoyes[0];
  ok(res.inscrits === 2 && res.achats === 1 && res.nonRemis === 1 && m.corps.to[0] === 'alertes@example.com' && m.cle === 'resume-2027-01-07'
    && /Léa : quiz \(profil curieux\)/.test(m.corps.html) && /Marc : liste des kits \(kit parents\)/.test(m.corps.html) && !/Ancien|Vieux|Erreur/.test(m.corps.html) && m.corps.subject === '[Lab] Ce matin : 2 inscrits, 1 achat',
    'résumé du matin : inscrits et achats des 24 dernières heures, emails non remis, un seul par jour');
  envoyes.length = 0;
  await alerte(env, 'paiement', '/emails 500', faux, maint);
  ok(envoyes.length === 1 && envoyes[0].cle === 'alerte-paiement-2027-01-07T07' && /Stripe va réessayer/.test(envoyes[0].corps.html), 'alerte : erreur de paiement signalée tout de suite, une fois par heure au plus');
  envoyes.length = 0;
  const ko = await verifierSite(env, faux, maint, async () => {});
  ok(ko.length === 1 && /quiz/.test(ko[0]) && envoyes.length === 1 && envoyes[0].cle === 'site-ko-2027-01-07-1', 'site : page en panne repérée après une seconde chance, une alerte toutes les 6 h au plus');
  envoyes.length = 0;
  await alerte({ RESEND_API_KEY: 're_test' }, 'formulaire', 'x', faux, maint);
  ok(envoyes.length === 0, 'sans adresse ALERTE_A posée, rien ne part');
}
