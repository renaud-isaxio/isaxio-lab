// Banc d'essai du formulaire : une personne ne reçoit la séquence de bienvenue qu'une seule fois.
// Rien n'est envoyé : les appels à Resend sont interceptés. Usage : node _serveur/test-formulaires.mjs
import { traiter } from './formulaires.js';
import assert from 'node:assert/strict';

let appels, contact;
globalThis.fetch = async (url, o = {}) => {
  const chemin = url.replace('https://api.resend.com', ''), corps = o.body ? JSON.parse(o.body) : null;
  appels.push({ m: o.method || 'GET', chemin, corps });
  if ((o.method || 'GET') === 'GET') return new Response(JSON.stringify(contact.corps || {}), { status: contact.statut });
  return new Response('{"id":"x"}');
};
let ip = 0;
async function envoyer(avant, donnees = {}, enPlus = {}) {
  appels = []; contact = avant;
  const r = await traiter(new Request('https://x/', { method: 'POST', headers: { Origin: 'https://lab.isaxio.com', 'CF-Connecting-IP': 'ip' + ip++ },
    body: JSON.stringify({ email: 'Camille@example.com', prenom: 'Camille', consentement: 'oui', source: 'gratuit-voix', ...donnees }) }), { RESEND_API_KEY: 'x', SEGMENT_INSCRITS: 'seg', ...enPlus });
  return { statut: r.status, sequence: appels.filter((a) => a.chemin === '/events/send').length, emails: appels.filter((a) => a.chemin === '/emails').map((a) => a.corps), contacts: appels.filter((a) => a.chemin === '/contacts').length };
}
const inscrit = { statut: 200, corps: { properties: { INSCRIPTION: { value: '2026-12-22', type: 'string' } } } };
const cas = {
  'nouvelle personne : séquence, pas de mail direct': async () => { const r = await envoyer({ statut: 404 }); assert.deepEqual([r.statut, r.sequence, r.emails.length, r.contacts], [200, 1, 0, 1]); },
  'déjà inscrite : la ressource seule': async () => {
    const r = await envoyer(inscrit); assert.deepEqual([r.statut, r.sequence, r.emails.length, r.contacts], [200, 0, 1, 1]);
    assert.deepEqual(r.emails[0].to, ['camille@example.com']); assert.match(r.emails[0].html, /checklist-voix\.pdf/); assert.match(r.emails[0].text, /checklist-voix\.pdf/);
  },
  'cliente jamais inscrite par un formulaire : séquence': async () => { const r = await envoyer({ statut: 200, corps: { properties: { SOURCE: { value: 'achat' } } } }); assert.deepEqual([r.sequence, r.emails.length], [1, 0]); },
  'lecture du contact en panne : inscription gardée': async () => { const r = await envoyer({ statut: 500 }); assert.deepEqual([r.statut, r.sequence], [200, 1]); },
  'prénom avec du HTML : neutralisé': async () => { const r = await envoyer(inscrit, { prenom: '<b>x</b>' }); assert.ok(!r.emails[0].html.includes('<b>')); },
};
for (const [source, lien] of [['gratuit-guide', /guide-ia-apres-60-ans\.pdf/], ['famille-cycle', /famille\/cycle\//]])
  cas[source + ' : acceptée, le bon lien part'] = async () => { const r = await envoyer(inscrit, { source }); assert.equal(r.statut, 200); assert.match(r.emails[0].text, lien); };
const W = { LIEN_MEET_WEBINAIRE: 'https://meet.example/abc' }, vrai = Date.now;
const le = async (quand, f) => { Date.now = () => Date.parse(quand); try { return await f(); } finally { Date.now = vrai; } };
cas['webinaire : confirmation et rappel la veille à 18 h, avec le lien, sans séquence'] = () => le('2026-12-28T10:00:00Z', async () => {
  for (const avant of [{ statut: 404 }, inscrit]) { const r = await envoyer(avant, { source: 'famille-webinaire' }, W);
    assert.deepEqual([r.statut, r.sequence, r.emails.length], [200, 0, 2]); assert.equal(r.emails[0].scheduled_at, undefined); assert.equal(r.emails[1].scheduled_at, '2027-01-15T17:00:00Z');
    for (const e of r.emails) assert.match(e.text, /https:\/\/meet\.example\/abc/); }
});
cas['webinaire : inscription le matin même, pas de rappel'] = () => le('2027-01-16T07:00:00Z', async () => { const r = await envoyer(inscrit, { source: 'famille-webinaire' }, W); assert.equal(r.emails.length, 1); });
cas['Renaud est prévenu de chaque inscription (si ALERTE_A est posé)'] = async () => { const r = await envoyer({ statut: 404 }, {}, { ALERTE_A: 'alerte@example.com' });
  assert.deepEqual([r.statut, r.sequence, r.emails.length], [200, 1, 1]); assert.deepEqual(r.emails[0].to, ['alerte@example.com']); assert.match(r.emails[0].subject, /Inscription : Camille/); };
cas['source inconnue : refusée'] = async () => { assert.equal((await envoyer({ statut: 404 }, { source: 'famille-autre' })).statut, 400); };
let rates = 0;
for (const [nom, f] of Object.entries(cas)) try { await f(); console.log('ok   ', nom); } catch (e) { rates++; console.log('RATÉ ', nom, '·', e.message.split('\n')[0]); }
process.exit(rates ? 1 : 0);
