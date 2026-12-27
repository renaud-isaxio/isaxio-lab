// Isaxio Lab · surveillance (demande de Renaud du 23/12/2026). Renaud est prévenu par email.
// L'adresse qui reçoit les alertes est le secret ALERTE_A du Worker (posé par Renaud : npx wrangler secret put ALERTE_A).
// Tant qu'il n'est pas posé, rien ne part.
// 1. resumeDuMatin : chaque matin (cron de 7 h UTC), les inscrits des dernières 24 h, les achats et les emails non remis.
// 2. alerte : tout de suite, si un formulaire ou un paiement échoue côté serveur. Une alerte par heure et par type au plus.
// 3. verifierSite : toutes les heures, l'accueil, la page du cours et le quiz doivent répondre. Une alerte toutes les 6 h au plus tant que ça dure.
// Rien n'est gardé ici : le résumé relit Resend (contacts créés, emails envoyés). Les clés d'idempotence de Resend évitent les doublons.

const DE = 'Isaxio Lab · veille <veille@isaxio.com>';
const LAB = 'https://lab.isaxio.com';
const PAGES = [['/', 'Isaxio'], ['/ia-au-quotidien/', 'mercredi'], ['/quiz/', 'quiz']];
const SOURCES = { quiz: 'quiz', kits: 'liste des kits', 'kits-fiche': 'fiche gratuite des kits', 'gratuit-donnees': 'checklist données', 'gratuit-voix': 'checklist voix clonée', 'gratuit-jouet': 'checklist jouet', 'gratuit-charte': 'charte', cercle: 'Cercle', atelier: 'atelier gratuit',
  'gratuit-guide': 'guide après 60 ans', 'famille-cycle': 'liste du cycle famille', 'famille-webinaire': 'webinaire famille' };
const esc = (s) => String(s || '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

async function api(env, f, methode, chemin, corps, cle) {
  const h = { Authorization: 'Bearer ' + env.RESEND_API_KEY, 'Content-Type': 'application/json' };
  if (cle) h['Idempotency-Key'] = cle;
  return f('https://api.resend.com' + chemin, { method: methode, headers: h, body: corps ? JSON.stringify(corps) : undefined });
}
async function prevenir(env, f, sujet, lignes, cle) {
  if (!env.ALERTE_A) return null;
  const html = '<div style="font-family:Arial,sans-serif;font-size:15px;line-height:1.55;color:#1a1612">' + lignes.map((l) => `<p style="margin:0 0 10px">${l}</p>`).join('') + '</div>';
  const text = lignes.map((l) => l.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')).join('\n');
  return api(env, f, 'POST', '/emails', { from: DE, to: [env.ALERTE_A], subject: sujet, html, text }, cle);
}
const dateResend = (s) => Date.parse(String(s).replace(' ', 'T').replace(/(\.\d{3})\d*/, '$1').replace(/\+00(:00)?$/, 'Z'));

// 2. alerte immédiate (formulaires.js et boutique.js l'appellent dans leurs blocs d'erreur)
export async function alerte(env, type, detail, f = fetch, maintenant = Date.now()) {
  try {
    const heure = new Date(maintenant).toISOString().slice(0, 13);
    await prevenir(env, f, `[Lab] Erreur : ${type}`, [
      `Une erreur vient de se produire sur ${type.startsWith('paiement') ? 'la réception d\'un paiement Stripe' : type === 'espace' ? 'l\'espace privé des kits' : 'un formulaire de lab.isaxio.com'}.`,
      `Détail technique : ${esc(String(detail || '').slice(0, 300))}`,
      type.startsWith('paiement') ? 'Stripe va réessayer tout seul. Si l\'erreur revient, regarde le webhook dans Stripe et les journaux du Worker dans Cloudflare.'
        : 'La personne a vu un message d\'erreur et peut réessayer. Si ça se répète, regarde les journaux du Worker dans Cloudflare.',
      'Tu ne recevras pas d\'autre alerte de ce type avant une heure.'], `alerte-${type}-${heure}`);
  } catch { /* une alerte qui échoue ne casse jamais la réponse */ }
}

// 2 bis. une inscription vient d'arriver (demande de Renaud du 27/12/2026) : un email tout de suite, en plus du résumé du matin
export async function nouvelInscrit(env, { prenom, email, source, detail, deja }, f = fetch) {
  try {
    await prevenir(env, f, `[Lab] Inscription : ${prenom} · ${SOURCES[source] || source}`, [
      `<b>${esc(prenom)}</b> &lt;${esc(email)}&gt;`, `Formulaire : ${esc(SOURCES[source] || source)}${detail ? ' (' + esc(detail) + ')' : ''}`,
      deja ? 'Cette personne était déjà inscrite.' : 'Première inscription.'], `inscrit-${source}-${email}-${new Date().toISOString().slice(0, 13)}`);
  } catch { /* prévenir Renaud ne bloque jamais une inscription */ }
}

// 3. le site répond-il ?
export async function verifierSite(env, f = fetch, maintenant = Date.now(), attendre = (ms) => new Promise((r) => setTimeout(r, ms))) {
  const tester = async () => {
    const ko = [];
    for (const [p, mot] of PAGES) {
      try {
        const r = await f(LAB + p + '?veille=' + maintenant, { headers: { 'User-Agent': 'isaxio-veille' }, redirect: 'follow' });
        const t = r.ok ? await r.text() : '';
        if (!r.ok || !t.includes(mot)) ko.push(`${p} (${r.status}${r.ok ? ', page incomplète' : ''})`);
      } catch (e) { ko.push(`${p} (injoignable)`); }
    }
    return ko;
  };
  let ko = await tester();
  if (ko.length) { await attendre(30e3); ko = await tester(); }   // une seconde chance, 30 s plus tard
  if (!ko.length) return [];
  const d = new Date(maintenant), tranche = `${d.toISOString().slice(0, 10)}-${Math.floor(d.getUTCHours() / 6)}`;
  await prevenir(env, f, '[Lab] Le site ne répond plus', [
    'lab.isaxio.com ne répond pas correctement, deux fois de suite à 30 secondes d\'écart :',
    ...ko.map((x) => '· ' + esc(x)),
    'Le site est hébergé sur GitHub Pages (dépôt renaud-isaxio/isaxio-lab). Regarde d\'abord <a href="https://www.githubstatus.com">githubstatus.com</a>, puis le dernier envoi sur le dépôt.',
    'Je revérifie toutes les heures. Prochaine alerte dans 6 h au plus tôt si ça dure.'], `site-ko-${tranche}`);
  return ko;
}

// 1. le résumé du matin
export async function resumeDuMatin(env, f = fetch, maintenant = Date.now()) {
  const depuis = maintenant - 24 * 3600e3;
  // les contacts créés depuis 24 h (la liste arrive du plus récent au plus ancien)
  const nouveaux = [];
  let apres = '', fini = false;
  for (let page = 0; page < 5 && !fini; page++) {
    const r = await api(env, f, 'GET', '/contacts?limit=100' + (apres ? '&after=' + apres : ''));
    if (!r.ok) break;
    const d = await r.json();
    for (const c of d.data || []) { if (dateResend(c.created_at) >= depuis) nouveaux.push(c); else fini = true; }
    if (!d.has_more || !(d.data || []).length) break;
    apres = d.data[d.data.length - 1].id;
  }
  const lignesInscrits = [];
  for (const c of nouveaux.slice(0, 30)) {   // au plus 30 fiches lues, pour rester sous la limite d'appels du Worker
    let pr = {};
    try { const r = await api(env, f, 'GET', '/contacts/' + c.id); if (r.ok) pr = (await r.json()).properties || {}; } catch { /* fiche illisible : on garde le prénom */ }
    const v = (k) => String((pr[k] && typeof pr[k] === 'object' ? pr[k].value : pr[k]) || '');
    const quoi = v('ACHAT') ? 'achat : ' + v('ACHAT') : (SOURCES[v('SOURCE')] || v('SOURCE') || '?');
    const plus = [v('PROFIL') && 'profil ' + v('PROFIL'), v('KIT') && 'kit ' + v('KIT')].filter(Boolean).join(', ');
    lignesInscrits.push(`· ${esc(c.first_name || v('PRENOM') || '(sans prénom)')} : ${esc(quoi)}${plus ? ' (' + esc(plus) + ')' : ''}${c.unsubscribed ? ', sans emails' : ''}`);
  }
  if (nouveaux.length > 30) lignesInscrits.push(`· et ${nouveaux.length - 30} autres (voir Resend, Contacts)`);
  // les achats (alertes déjà envoyées) et les emails non remis, d'après les emails envoyés depuis 24 h
  const achats = [], nonRemis = [];
  const r = await api(env, f, 'GET', '/emails?limit=100');
  if (r.ok) for (const e of (await r.json()).data || []) {
    if (dateResend(e.created_at) < depuis) continue;
    if (/^\[(Lab|Boutique)\] (?!Erreur|Le site|Ce matin|Inscription)/.test(e.subject || '')) achats.push('· ' + esc(e.subject.replace(/^\[(Lab|Boutique)\] /, '')));
    if (['bounced', 'complained', 'failed'].includes(e.last_event)) nonRemis.push(`· « ${esc(e.subject)} » : ${e.last_event === 'complained' ? 'signalé comme indésirable' : 'non remis'}`);
  }
  const jour = new Date(maintenant).toISOString().slice(0, 10);
  const lignes = [
    `<b>Inscrits des dernières 24 h : ${nouveaux.length}</b>`, ...(lignesInscrits.length ? lignesInscrits : ['· personne']),
    `<b>Achats : ${achats.length}</b>`, ...(achats.length ? achats : ['· aucun']),
  ];
  if (nonRemis.length) lignes.push(`<b>Emails non remis : ${nonRemis.length}</b>`, ...nonRemis);
  lignes.push('<a href="https://resend.com/audience">Voir les contacts dans Resend</a>');
  const sujet = `[Lab] Ce matin : ${nouveaux.length} inscrit${nouveaux.length > 1 ? 's' : ''}, ${achats.length} achat${achats.length > 1 ? 's' : ''}`;
  await prevenir(env, f, sujet, lignes, 'resume-' + jour);
  return { inscrits: nouveaux.length, achats: achats.length, nonRemis: nonRemis.length };
}
