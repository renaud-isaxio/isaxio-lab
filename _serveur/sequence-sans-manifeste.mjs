// Séquence de bienvenue du Lab, version du 22/12/2026 (le manifeste a quitté le site).
// (Resend recalcule l'alias à partir du nom si on ne le renvoie pas : on le renvoie toujours.)
// Met à jour les 3 modèles déjà branchés sur l'automatisation « Bienvenue Isaxio Lab » (mêmes alias, mêmes variables), puis les republie.
// Usage : RESEND_API_KEY=re_... node _serveur/sequence-sans-manifeste.mjs            (met à jour et publie)
//         RESEND_API_KEY=re_... node _serveur/sequence-sans-manifeste.mjs essai a@b.fr  (envoie les 3 emails à cette adresse, objet précédé de [Essai])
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
const pied = '<p style="color:#6b655c;font-size:13px;margin-top:32px">Tu reçois cet email parce que tu as laissé ton adresse sur lab.isaxio.com. <a href="{{{RESEND_UNSUBSCRIBE_URL}}}" style="color:#6b655c">Me désinscrire</a></p>';
const html = (paras) => '<div style="font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.55;color:#1a1612;max-width:560px">' + paras.map((p) => '<p>' + p + '</p>').join('') + pied + '</div>';
const texte = (paras) => paras.map((p) => p.replace(/<br>/g, '\n').replace(/<[^>]+>/g, '')).join('\n\n') + '\n\nMe désinscrire : {{{RESEND_UNSUBSCRIBE_URL}}}';
const GARANTIE = false; // à passer à true seulement après « garantie validée » (et la garantie écrite dans les CGV)

export const MODELES = [
  { alias: 'lab-bienvenue-1', name: 'Lab · bienvenue 1 · ta ressource', subject: 'Ta ressource est là',
    paras: ['Salut {{{PRENOM}}},', 'Voilà ce que tu as demandé, {{{RESSOURCE_NOM}}} : <a href="{{{RESSOURCE_LIEN}}}">{{{RESSOURCE_LIEN}}}</a>',
      'Tu viens de faire le premier pas, et c\'est le plus dur. La plupart des gens en restent à « il faudrait que je m\'y mette ».',
      'Une question ? Réponds simplement à cet email, c\'est Renaud qui lit.', 'Renaud et Karim, Isaxio Lab'] },
  { alias: 'lab-bienvenue-2', name: 'Lab · bienvenue 2 · le réflexe qui change tout', subject: 'Le réflexe qui change tout',
    paras: ['Salut {{{PRENOM}}},', 'Un réflexe évite presque toutes les galères avec l\'IA : elle peut se tromper, avec beaucoup d\'assurance. Une date, une loi, un chiffre inventé, dit sur un ton très sûr.',
      'Donc pour tout ce qui compte (argent, santé, papiers, travail), tu vérifies.',
      'Petit exercice pour aujourd\'hui : demande-lui quelque chose que tu connais par cœur, ton métier, ta ville, ton sport. Et regarde où elle se trompe. Tu vas voir, ça rassure, et ça rend beaucoup plus fort.', 'Renaud'] },
  { alias: 'lab-bienvenue-3', name: 'Lab · bienvenue 3 · une heure, plus à côté', subject: 'Une heure, et tu ne passes plus à côté',
    paras: ['Salut {{{PRENOM}}},', 'Si tu veux vraiment prendre l\'IA en main, sans y passer tes soirées, on fait un cours d\'une heure le mercredi midi, en visio. Pour débutants, sans rien installer. 20 €.',
      'En une heure : comment poser une bonne question, à quoi ça sert vraiment au quotidien et au travail, et comment repérer les erreurs et les arnaques.',
      'Les prochaines dates : <a href="https://lab.isaxio.com/ia-au-quotidien/">lab.isaxio.com/ia-au-quotidien/</a>',
      'Et si tu préfères une séance rien que pour toi, ou si c\'est pour ton entreprise, réponds à cet email.' + (GARANTIE ? '<br>Et si l\'heure ne t\'apporte rien, on te rembourse.' : ''), 'Renaud'] },
];

const [mode, adresse] = process.argv.slice(2);
if (mode === 'essai') {
  if (!adresse) { console.error('Donne l\'adresse d\'essai.'); process.exit(1); }
  const vals = { PRENOM: 'Renaud', RESSOURCE_NOM: 'les 5 réflexes contre la voix clonée', RESSOURCE_LIEN: 'https://lab.isaxio.com/media/ressources/checklist-voix.pdf', RESEND_UNSUBSCRIBE_URL: 'https://lab.isaxio.com/' };
  const remplir = (s) => s.replace(/\{\{\{(\w+)\}\}\}/g, (_, k) => vals[k] ?? '');
  for (const m of MODELES) {
    const r = await api('POST', '/emails', { from: DE, to: [adresse], reply_to: 'renaud@isaxio.com', subject: '[Essai] ' + m.subject, html: remplir(html(m.paras)), text: remplir(texte(m.paras)) });
    console.log('essai envoyé', m.alias, r.id); await pause(600);
  }
} else {
  for (const m of MODELES) {
    await api('PATCH', '/templates/' + m.alias, { alias: m.alias, name: m.name, subject: m.subject, from: DE, reply_to: 'renaud@isaxio.com', html: html(m.paras), text: texte(m.paras) });
    await api('POST', '/templates/' + m.alias + '/publish');
    const t = await api('GET', '/templates/' + m.alias);
    console.log('publié', m.alias, '·', t.subject, '·', (t.html || '').includes('manifeste') ? 'MANIFESTE ENCORE LÀ' : 'sans manifeste');
    await pause(400);
  }
}
