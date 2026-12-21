// Boutique (brief du 21/12/2026) : ajoute dans Resend les propriétés des achats et l'automatisation
// « Bienvenue acheteurs Isaxio Lab » (événement lab.boutique.optin → 2 jours → email 2 → 3 jours → email 3).
// L'email 1 (« Ta ressource est là ») sert aux ressources gratuites, il n'est pas envoyé aux acheteurs.
// Usage : node _serveur/installer-boutique-resend.mjs   (lit la clé dans ~/.config/isaxio/resend.env ; relançable sans doublon)
import { readFileSync } from 'node:fs';
import { homedir } from 'node:os';
const cle = (process.env.RESEND_API_KEY || readFileSync(homedir() + '/.config/isaxio/resend.env', 'utf8').match(/RESEND_API_KEY=(\S+)/)?.[1] || '').trim();
const api = async (methode, chemin, corps) => {
  const r = await fetch('https://api.resend.com' + chemin, { method: methode, headers: { Authorization: 'Bearer ' + cle, 'Content-Type': 'application/json' }, body: corps ? JSON.stringify(corps) : undefined });
  const t = await r.text(); let d; try { d = JSON.parse(t); } catch { d = t; }
  if (!r.ok) throw new Error(methode + ' ' + chemin + ' ' + r.status + ' ' + t);
  return d;
};
const pause = (ms) => new Promise((r) => setTimeout(r, ms));
for (const key of ['ACHAT', 'ACHAT_DATE', 'KIT_PARENTS', 'SIGNE_MANIFESTE']) {
  try { await api('POST', '/contact-properties', { key, type: 'string', fallback_value: '' }); console.log('propriété créée', key); }
  catch (e) { console.log('propriété', key, /already|exist|409|422/i.test(e.message) ? 'déjà là' : e.message.slice(0, 160)); }
  await pause(300);
}
const NOM = 'Bienvenue acheteurs Isaxio Lab';
const deja = ((await api('GET', '/automations')).data || []).find((a) => a.name === NOM);
if (deja) { console.log('automatisation déjà là', deja.id, deja.status); process.exit(0); }
const modeles = (await api('GET', '/templates?limit=100')).data || [];
const id = (alias) => (modeles.find((m) => m.alias === alias) || {}).id;
if (!id('lab-bienvenue-2') || !id('lab-bienvenue-3')) throw new Error('modèles lab-bienvenue-2/3 introuvables');
const vars = { PRENOM: { var: 'contact.properties.PRENOM' } };
const a = await api('POST', '/automations', {
  name: NOM,
  steps: [
    { key: 'depart', type: 'trigger', config: { event_name: 'lab.boutique.optin' } },
    { key: 'attente_2j', type: 'delay', config: { duration: '2 days' } },
    { key: 'email_2', type: 'send_email', config: { template: { id: id('lab-bienvenue-2'), variables: vars } } },
    { key: 'attente_3j', type: 'delay', config: { duration: '3 days' } },
    { key: 'email_3', type: 'send_email', config: { template: { id: id('lab-bienvenue-3'), variables: vars } } },
  ],
  connections: [
    { from: 'depart', to: 'attente_2j', type: 'default' }, { from: 'attente_2j', to: 'email_2', type: 'default' },
    { from: 'email_2', to: 'attente_3j', type: 'default' }, { from: 'attente_3j', to: 'email_3', type: 'default' },
  ],
});
await pause(300);
await api('PATCH', '/automations/' + a.id, { status: 'enabled' });
console.log('automatisation créée et activée', a.id);
