// Installe dans Resend les propriétés de contact, les 3 modèles d'email et l'automatisation « Bienvenue Isaxio Lab ».
// Usage : RESEND_API_KEY=re_... node _serveur/installer-resend.mjs   (à ne lancer qu'une fois, déjà fait le 21/12/2026)
// Les textes ci-dessous sont ceux du 21/12. Les textes en service depuis le 22/12 sont dans sequence-sans-manifeste.mjs.
const cle = process.env.RESEND_API_KEY;
if (!cle) { console.error('Il manque RESEND_API_KEY.'); process.exit(1); }
const api = async (methode, chemin, corps) => {
  const r = await fetch('https://api.resend.com' + chemin, { method: methode, headers: { Authorization: 'Bearer ' + cle, 'Content-Type': 'application/json' }, body: corps ? JSON.stringify(corps) : undefined });
  const t = await r.text(); let d; try { d = JSON.parse(t); } catch { d = t; }
  if (!r.ok) throw new Error(methode + ' ' + chemin + ' ' + r.status + ' ' + t);
  return d;
};
const pause = (ms) => new Promise((r) => setTimeout(r, ms));
const DE = 'Renaud · Isaxio Lab <renaud@isaxio.com>';

// 1. propriétés (déjà existantes = on passe)
for (const key of ['PRENOM', 'SOURCE', 'PROFIL', 'COULOIR', 'KIT', 'INSCRIPTION', 'RESSOURCE_NOM', 'RESSOURCE_LIEN', 'RESSOURCE_LIEN_2']) {
  try { await api('POST', '/contact-properties', { key, type: 'string', fallback_value: '' }); console.log('propriété', key); }
  catch (e) { console.log('propriété', key, 'déjà là ou refusée :', String(e.message).slice(0, 120)); }
  await pause(250);
}

// 2. modèles
const pied = '<p style="color:#6b655c;font-size:13px;margin-top:32px">Tu reçois cet email parce que tu as laissé ton adresse sur lab.isaxio.com. <a href="{{{RESEND_UNSUBSCRIBE_URL}}}" style="color:#6b655c">Me désinscrire</a></p>';
const html = (paras) => '<div style="font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.55;color:#1a1612;max-width:560px">' + paras.map((p) => '<p>' + p + '</p>').join('') + pied + '</div>';
const texte = (paras) => paras.map((p) => p.replace(/<br>/g, '\n').replace(/<[^>]+>/g, '')).join('\n\n') + '\n\nMe désinscrire : {{{RESEND_UNSUBSCRIBE_URL}}}';
const V = (key, fallback_value = '') => ({ key, type: 'string', fallback_value });

const modeles = [
  { alias: 'lab-bienvenue-1', name: 'Lab · bienvenue 1 · ta ressource', subject: 'Ta ressource est là', variables: [V('PRENOM', 'toi'), V('RESSOURCE_NOM', 'ta ressource'), V('RESSOURCE_LIEN', 'https://lab.isaxio.com/gratuit/')],
    paras: ['Salut {{{PRENOM}}},', 'Voilà ce que tu as demandé, {{{RESSOURCE_NOM}}} : <a href="{{{RESSOURCE_LIEN}}}">{{{RESSOURCE_LIEN}}}</a>',
      'Une chose avant de filer. Personne n\'est en retard avec l\'IA. Tout le monde découvre en même temps, même ceux qui font semblant de tout savoir.',
      'Si tu as une question, réponds simplement à cet email. C\'est Renaud qui lit.', 'À bientôt,<br>Renaud et Karim, Isaxio Lab'] },
  { alias: 'lab-bienvenue-2', name: 'Lab · bienvenue 2 · la règle qui change tout', subject: 'La règle qui change tout', variables: [V('PRENOM', 'toi')],
    paras: ['Salut {{{PRENOM}}},', 'Sur les dix règles de notre manifeste, il y en a une qui évite presque toutes les galères : l\'IA se trompe avec aplomb.',
      'Elle peut t\'inventer une date, une loi, un chiffre, avec un ton très sûr. Donc pour tout ce qui compte (argent, santé, papiers, travail), tu vérifies.',
      'Un petit exercice pour aujourd\'hui : demande-lui quelque chose que tu connais très bien, ton métier, ta ville, ton club de sport. Et regarde où elle se trompe. Tu vas voir, ça rassure.', 'Renaud'] },
  { alias: 'lab-bienvenue-3', name: 'Lab · bienvenue 3 · une heure un mercredi midi', subject: 'Une heure, un mercredi midi', variables: [V('PRENOM', 'toi')],
    paras: ['Salut {{{PRENOM}}},', 'Si tu veux aller plus loin sans y passer tes soirées, on fait un cours d\'une heure le mercredi de 12 h à 13 h, en visio. Pour débutants, rien à installer. 20 €.',
      'On y voit comment poser une bonne question, à quoi ça sert vraiment au quotidien, et comment repérer les erreurs et les arnaques.',
      'Les dates sont ici : <a href="https://lab.isaxio.com/ia-au-quotidien/">lab.isaxio.com/ia-au-quotidien</a>',
      'Et si tu préfères une séance rien que pour toi, ou si c\'est pour ton entreprise, réponds-moi, on regarde ensemble.', 'Renaud'] },
];
const ids = {};
for (const m of modeles) {
  const t = await api('POST', '/templates', { name: m.name, alias: m.alias, from: DE, reply_to: 'renaud@isaxio.com', subject: m.subject, html: html(m.paras), text: texte(m.paras), variables: m.variables });
  await api('POST', '/templates/' + t.id + '/publish');
  ids[m.alias] = t.id; console.log('modèle publié', m.alias, t.id);
  await pause(300);
}

// 3. automatisation
const vars = (liste) => Object.fromEntries(liste.map((k) => [k, { var: 'contact.properties.' + k }]));
const a = await api('POST', '/automations', {
  name: 'Bienvenue Isaxio Lab',
  steps: [
    { key: 'depart', type: 'trigger', config: { event_name: 'lab.inscription' } },
    { key: 'email_1', type: 'send_email', config: { template: { id: ids['lab-bienvenue-1'], variables: vars(['PRENOM', 'RESSOURCE_NOM', 'RESSOURCE_LIEN']) } } },
    { key: 'attente_2j', type: 'delay', config: { duration: '2 days' } },
    { key: 'email_2', type: 'send_email', config: { template: { id: ids['lab-bienvenue-2'], variables: vars(['PRENOM']) } } },
    { key: 'attente_3j', type: 'delay', config: { duration: '3 days' } },
    { key: 'email_3', type: 'send_email', config: { template: { id: ids['lab-bienvenue-3'], variables: vars(['PRENOM']) } } },
  ],
  connections: [
    { from: 'depart', to: 'email_1', type: 'default' }, { from: 'email_1', to: 'attente_2j', type: 'default' },
    { from: 'attente_2j', to: 'email_2', type: 'default' }, { from: 'email_2', to: 'attente_3j', type: 'default' },
    { from: 'attente_3j', to: 'email_3', type: 'default' },
  ],
});
console.log('automatisation créée', a.id);
console.log(JSON.stringify(await api('GET', '/automations/' + a.id)).slice(0, 400));
