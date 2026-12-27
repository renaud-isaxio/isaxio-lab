// Isaxio Lab · les emails qui suivent un achat (brief « formules et tunnel » du 22/12/2026, §2.5).
// Appelé par boutique.js quand Stripe confirme un paiement du cours, du programme, d'un coaching, du pack ou du passage au pack.
// Les suivis (lendemain du cours, rappel du bonus, veille des lives) sont programmés dans Resend (scheduled_at, 30 jours au plus).
// Au-delà de 29 jours, Renaud reçoit une alerte pour les envoyer lui-même : rien ne se perd.
// Règle : un client ne reçoit jamais la séquence commerciale d'une offre qu'il a déjà achetée (propriété ACHATS du contact).
// Variables (wrangler.toml, vides tant que Renaud ne les a pas données) : LIEN_MEET, LIEN_GROUPE, LIEN_RDV, LIEN_FICHE_COURS.
// Les dates du programme, le bonus et le lien du passage au pack viennent du site : https://lab.isaxio.com/programme/infos.json

const DE = 'Renaud · Isaxio Lab <renaud@isaxio.com>';
const RENAUD = 'renaud@isaxio.com';
const LAB = 'https://lab.isaxio.com';
const INFOS = LAB + '/programme/infos.json';
const JOUR = 864e5;
const MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];
const JOURS = ['dimanche', 'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi'];
const esc = (s) => String(s || '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const lienA = (u, t) => `<a href="${esc(u)}">${esc(t || u.replace(/^https:\/\//, ''))}</a>`;

export function dateFr(iso) { // « mercredi 6 janvier »
  const d = new Date(iso.slice(0, 10) + 'T12:00:00Z');
  return `${JOURS[d.getUTCDay()]} ${d.getUTCDate()}${d.getUTCDate() === 1 ? 'er' : ''} ${MOIS[d.getUTCMonth()]}`;
}
// « 2027-02-04T20:30 » → « 20 h 30 »
export const heureFr = (iso) => `${Number(iso.slice(11, 13))} h${iso.slice(14, 16) === '00' ? '' : ' ' + iso.slice(14, 16)}`;
// heure de Paris → instant UTC (hiver +1, été +2 : on lit le décalage réel pour la date)
export function paris(isoDate, h, m = 0) {
  const approx = new Date(`${isoDate}T${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:00Z`);
  const p = new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Paris', hour: '2-digit', hourCycle: 'h23' }).format(approx);
  return new Date(approx.getTime() - (Number(p) - h) * 3600e3);
}
const plusJours = (iso, n) => new Date(new Date(iso.slice(0, 10) + 'T12:00:00Z').getTime() + n * JOUR).toISOString().slice(0, 10);

// ───────── les textes (passés par contenu-humain puis humanizer)
// demande d'avis (26/12/2026) : l'accord écrit est dans la réponse, à recopier dans _content/temoignages.json (champ accord = date)
const AVIS = 'Un service : qu\'est-ce que tu fais maintenant avec l\'IA que tu ne faisais pas avant ? Réponds en une ou deux phrases, même si tu n\'as pas tout aimé. Si tu es d\'accord pour que je publie ta réponse sur le site avec ton prénom et ta ville, écris « d\'accord pour publier ». Sinon, je la garde pour moi.';

export function textes(type, p, x = {}) {
  const salut = `Salut ${esc(p || 'à toi')},`;
  const facture = 'Une question sur ton paiement ? Réponds simplement à cet email.';
  const questions = ['Réponds simplement à cet email avec trois lignes :', '1. Ce que tu veux faire avec l\'IA.<br>2. Ce qui t\'inquiète.<br>3. L\'appareil que tu utilises (téléphone, ordinateur, les deux).'];
  switch (type) {
    case 'cours': return [`C'est réservé : ton cours du ${x.date}`, [salut,
      `C'est noté, ta place est réservée pour le ${x.date}, de 12 h à 13 h, en visio.`,
      x.meet ? `Le lien Google Meet : ${lienA(x.meet)}` : 'Je t\'envoie le lien Google Meet la veille du cours.',
      'Une seule préparation : note une question que tu veux poser. Une vraie, tirée de ta semaine. On y répond en direct.',
      facture, 'À mercredi,<br>Renaud']];
    case 'cours-veille': return [`Demain midi : ton cours, ${x.date}`, [salut,
      `C'est demain, ${x.date}, de 12 h à 13 h, en visio.`,
      x.meet ? `Le lien Google Meet, à ouvrir cinq minutes avant : ${lienA(x.meet)}` : 'Le lien Google Meet arrive demain matin.',
      'Garde ta question sous la main. On y répond en direct.', 'À demain,<br>Renaud']];
    case 'cours-lendemain': return ['Ta fiche récap du cours, et la suite', [salut, 'Merci pour le cours d\'hier.',
      x.fiche ? `Comme promis, ta fiche récap : ${lienA(x.fiche, 'la fiche du cours (PDF)')}` : 'Comme promis, ta fiche récap arrive aujourd\'hui, en réponse à cet email.',
      `Et les 3 checklists (données, voix clonée, jouets), à garder sous la main : ${lienA(LAB + '/gratuit/')}`,
      'Tu as encore 7 jours pour me poser tes questions. Réponds à cet email, c\'est moi qui lis.',
      AVIS,
      ...(x.programme ? ['Tu as aimé l\'heure ? En 4 semaines, tu la prends vraiment en main. Un petit groupe, un live par semaine, des exercices sur tes vrais dossiers.', lienA(LAB + '/programme/', 'Voir le programme')] : []),
      'Renaud']];
    case 'cours-bonus': return [`Ton bonus pour le programme s'arrête le ${x.fin}`, [salut,
      'Un seul rappel, promis.',
      `Si tu t'inscris au programme « Prends l'IA en main » avant le ${x.fin}, tu as un coaching individuel de 30 minutes offert, rien que toi et moi.`,
      `Tout est ici : ${lienA(LAB + '/programme/')}`, 'Renaud']];
    case 'programme': return ['Bienvenue dans le programme « Prends l\'IA en main »', [salut, 'Bienvenue. On va passer 4 semaines ensemble, et à la fin tu t\'en serviras tous les jours.',
      x.dates.length ? 'Tes 4 lives, 75 minutes chacun :<br>' + x.dates.map((d, i) => `Live ${i + 1} : ${dateFr(d)} à ${heureFr(d)}`).join('<br>') : 'Je t\'envoie les dates des 4 lives très vite.',
      x.groupe ? `Le groupe privé, pour tes questions entre deux lives : ${lienA(x.groupe)}` : 'Le lien du groupe privé arrive avant le premier live.',
      'Ton questionnaire de départ, pour que le programme colle à ta vie :', ...questions.slice(1),
      'Je te préviens la veille de chaque live.', facture, 'À très vite,<br>Renaud']];
    case 'programme-veille': return [`Demain : live ${x.n} du programme`, [salut,
      `Demain, ${dateFr(x.date)} à ${heureFr(x.date)}, c'est le live ${x.n} sur 4. 75 minutes, en visio.`,
      x.groupe ? `Le lien est dans le groupe privé : ${lienA(x.groupe)}` : 'Le lien du live arrive demain matin.',
      'Si tu ne peux pas venir, pas de souci : le replay est en ligne le lendemain.', 'À demain,<br>Renaud']];
    case 'coaching': case 'pack': return [type === 'pack' ? 'Ton pack 3 coachings est réservé' : 'Ton coaching est réservé', [salut,
      type === 'pack' ? 'Merci, tes 3 coachings individuels sont réservés. On les espace comme tu veux.' : 'Merci, ton coaching individuel est réservé. Une heure rien que pour toi.',
      'Ton questionnaire de préparation, cinq minutes :', ...questions,
      x.rdv ? `Pour choisir ton heure : ${lienA(x.rdv)}` : 'Je t\'écris sous 24 h pour fixer l\'heure avec toi.',
      facture, 'Renaud']];
    case 'passage': return ['Tu passes au pack 3 coachings', [salut, 'C\'est noté : tu as deux coachings de plus. On garde le même fonctionnement, ta fiche perso après chaque séance.',
      x.rdv ? `Pour choisir tes prochaines heures : ${lienA(x.rdv)}` : 'Je t\'écris pour fixer les prochaines dates.', facture, 'Renaud']];
    case 'apres-coaching': return ['Et si on continuait ?', [salut, 'Merci pour cette heure. Ta fiche perso est dans l\'email précédent.', AVIS,
      `Si tu veux un vrai suivi, tu peux passer au pack 3 coachings pour ${x.prix} € de plus. Deux heures de plus, espacées comme tu veux : on installe, tu essaies, on ajuste.`,
      lienA(x.lien, 'Je passe au pack'), 'Et si tu préfères t\'arrêter là, aucun souci. Tu as toujours 7 jours pour me poser tes questions par email.', 'Renaud']];
  }
}

// ───────── envoi
const html = (paras) => '<div style="font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.55;color:#1a1612;max-width:560px">' + paras.map((p) => `<p>${p}</p>`).join('') + '</div>';
const texte = (paras) => paras.map((p) => p.replace(/<br>/g, '\n').replace(/<a href="([^"]+)">[^<]*<\/a>/g, '$1').replace(/<[^>]+>/g, '').replace(/&amp;/g, '&')).join('\n\n');

export function outils(env, f = fetch) {
  async function api(methode, chemin, corps, cle) {
    const h = { Authorization: 'Bearer ' + env.RESEND_API_KEY, 'Content-Type': 'application/json' };
    if (cle) h['Idempotency-Key'] = cle;
    const r = await f('https://api.resend.com' + chemin, { method: methode, headers: h, body: corps ? JSON.stringify(corps) : undefined });
    if (!r.ok && r.status !== 404) throw new Error(chemin + ' ' + r.status);
    return r;
  }
  async function envoyer(a, [sujet, paras], cle, quand) {
    const c = { from: DE, to: [a], reply_to: RENAUD, subject: sujet, html: html(paras), text: texte(paras) };
    if (quand) c.scheduled_at = quand.toISOString();
    const r = await api('POST', '/emails', c, cle);
    try { return (await r.json()).id || null; } catch { return null; }
  }
  return { api, envoyer };
}

// ───────── les suivis à programmer pour un contact (au moment de l'achat, puis chaque matin par la tâche planifiée)
// Resend ne programme pas à plus de 30 jours : un suivi trop lointain attend que la tâche du matin le rattrape.
// PLANIFIES garde la liste de ce qui est déjà programmé : jamais deux fois le même email.
export function suivis(props, infos, env, prenom) {
  const achats = (props.ACHATS || '').split(',').filter(Boolean), out = [];
  const jour = props.COURS_DATE;
  if (jour && /^\d{4}-\d{2}-\d{2}$/.test(jour)) {
    out.push({ cle: `c${jour}-v`, quand: paris(plusJours(jour, -1), 18), msg: textes('cours-veille', prenom, { date: dateFr(jour), meet: env.LIEN_MEET }) });
    const avecProgramme = !achats.includes('programme');
    out.push({ cle: `c${jour}-l`, quand: paris(plusJours(jour, 1), 9, 30), promo: avecProgramme, msg: textes('cours-lendemain', prenom, { fiche: env.LIEN_FICHE_COURS, programme: avecProgramme }) });
    const fin = infos.programme.bonus_fin, j3 = plusJours(jour, 3);
    if (avecProgramme && fin && j3 <= fin) out.push({ cle: `c${jour}-b`, quand: paris(j3, 10), promo: true, msg: textes('cours-bonus', prenom, { fin: dateFr(fin) }) });
  }
  if (achats.includes('programme')) for (const [k, d] of (infos.programme.dates || []).entries())
    out.push({ cle: `p${d.slice(0, 10)}`, quand: paris(plusJours(d, -1), 18), msg: textes('programme-veille', prenom, { n: k + 1, date: d, groupe: env.LIEN_GROUPE }) });
  return out;
}

export async function planifier(O, email, items, deja, maintenant) {
  const cles = [], promo = [];
  for (const it of items) {
    if (deja.includes(it.cle)) continue;
    const t = it.quand.getTime();
    if (t <= maintenant + 60e3) { cles.push(it.cle); continue; } // passé : on ne l'envoie pas en retard
    if (t - maintenant > 29 * JOUR) continue;                   // trop loin : la tâche du matin le reprendra
    const id = await O.envoyer(email, it.msg, email + '-' + it.cle, it.quand);
    cles.push(it.cle); if (it.promo && id) promo.push(id);
  }
  return { cles, promo };
}

const valeur = (pr, k) => { const x = (pr || {})[k]; return String((x && typeof x === 'object' ? x.value : x) || ''); };
async function lireInfos(f) {
  try { const r = await f(INFOS, { cf: { cacheTtl: 60 } }); if (r.ok) return await r.json(); } catch { /* site injoignable */ }
  return { programme: { dates: [], bonus_fin: null }, passage_pack: { lien: '', prix: 150 }, cours: { dates: [] } };
}

// relance des inscrits (brief refonte) : le lundi, 2 jours avant chaque cours, un email à tous les inscrits du segment.
// Broadcast Resend : les désinscrits sont exclus et le lien de désinscription est ajouté. Une seule fois par cours (clé d'idempotence).
const PIED = '<p style="color:#6b655c;font-size:13px;margin-top:32px">Tu reçois cet email parce que tu as laissé ton adresse sur lab.isaxio.com. <a href="{{{RESEND_UNSUBSCRIBE_URL}}}" style="color:#6b655c">Me désinscrire</a></p>';
export function texteRelance(jour, lien, prix) {
  const d = dateFr(jour);
  return [`Mercredi midi, je t'apprends à te servir de l'IA`, ['Salut {{{contact.first_name|à toi}}},',
    `Mercredi ${d.replace('mercredi ', '')}, de 12 h à 13 h, je donne le cours du mercredi midi, en visio.`,
    'Une heure en petit groupe, sans jargon. Tu repars en sachant t\'en servir seul, pour toi, ta famille et ton travail.',
    `${prix ? `C'est ${prix} €, et tu` : 'Tu'} réserves ta place en un clic : ${lienA(lien, 'je réserve ma place')}`,
    'Tu as déjà ta place ? Alors ne tiens pas compte de ce message. À mercredi.', 'Renaud']];
}
export async function relanceCours(env, infos, f = fetch, maintenant = Date.now()) {
  const c = infos.cours || {};
  if (!env.SEGMENT_INSCRITS || !c.dates || !c.dates.length) return null;
  const auj = new Date(maintenant).toISOString().slice(0, 10), jour = plusJours(auj, 2);
  if (!c.dates.includes(jour)) return null;                    // pas de cours dans 2 jours (mercredi fermé, ou on n'est pas lundi)
  const lien = c.lien ? `${c.lien}?client_reference_id=mercredi-${jour}` : LAB + '/ia-au-quotidien/#resa';
  const [sujet, paras] = texteRelance(jour, lien, c.prix);
  const quand = paris(auj, 10);
  const corps = { segment_id: env.SEGMENT_INSCRITS, from: DE, reply_to: RENAUD, subject: sujet, name: `Relance cours ${jour}`,
    html: html(paras).replace(/<\/div>$/, PIED + '</div>'), text: texte(paras) + '\n\nMe désinscrire : {{{RESEND_UNSUBSCRIBE_URL}}}', send: true };
  if (quand.getTime() > maintenant + 120e3) corps.scheduled_at = quand.toISOString();
  const r = await outils(env, f).api('POST', '/broadcasts', corps, 'relance-cours-' + jour);
  return r.ok ? jour : null;
}

// la tâche du matin (wrangler.toml, [triggers]) : rattrape les suivis qui entrent dans la fenêtre des 30 jours
export async function tacheDuMatin(env, f = fetch, maintenant = Date.now()) {
  const O = outils(env, f), infos = await lireInfos(f);
  try { await relanceCours(env, infos, f, maintenant); } catch { /* la relance ne bloque jamais les suivis */ }
  let apres = '', n = 0;
  do {
    const r = await O.api('GET', '/contacts?limit=100' + (apres ? '&after=' + apres : ''));
    const page = await r.json();
    for (const c of page.data || []) {
      apres = c.id;
      const pr = ((await (await O.api('GET', '/contacts/' + encodeURIComponent(c.email))).json()).properties) || {};
      const props = { ACHATS: valeur(pr, 'ACHATS'), COURS_DATE: valeur(pr, 'COURS_DATE') };
      if (!props.COURS_DATE && !props.ACHATS.includes('programme')) continue;
      const deja = valeur(pr, 'PLANIFIES').split(',').filter(Boolean);
      const res = await planifier(O, c.email, suivis(props, infos, env, c.first_name || valeur(pr, 'PRENOM')), deja, maintenant);
      if (res.cles.length) {
        await O.api('PATCH', '/contacts/' + encodeURIComponent(c.email), { properties: { PLANIFIES: [...deja, ...res.cles].join(','),
          PROMO_IDS: [...valeur(pr, 'PROMO_IDS').split(',').filter(Boolean), ...res.promo].join(',') } });
        n += res.cles.length;
      }
      await new Promise((ok) => setTimeout(ok, 600)); // Resend : 2 requêtes par seconde
    }
    if (!page.has_more) break;
  } while (true);
  return n;
}

export async function suiteAchat(env, type, s, client, f = fetch, maintenant = Date.now()) {
  const O = outils(env, f);
  const { email, prenom, nom, achats } = client;
  const infos = await lireInfos(f);
  const id = s.id;
  const props = { ACHATS: [...new Set([...achats, type])].join(','), COURS_DATE: client.coursDate || '' };

  if (type === 'cours') {
    const jour = props.COURS_DATE = (String(s.client_reference_id || '').match(/^mercredi-(\d{4}-\d{2}-\d{2})$/) || [])[1] || '';
    await O.envoyer(email, textes('cours', prenom, { date: jour ? dateFr(jour) : 'mercredi', meet: env.LIEN_MEET }), id + '-cours');
  }
  if (type === 'programme') {
    await O.envoyer(email, textes('programme', prenom, { dates: infos.programme.dates || [], groupe: env.LIEN_GROUPE }), id + '-programme');
    // il a acheté le programme : on annule les relances du programme encore programmées (après un cours)
    for (const e of String(client.promo || '').split(',').filter(Boolean)) await O.api('POST', `/emails/${e}/cancel`).catch(() => {});
  }
  if (type === 'coaching' || type === 'pack') await O.envoyer(email, textes(type, prenom, { rdv: env.LIEN_RDV }), id + '-' + type);
  if (type === 'passage') await O.envoyer(email, textes('passage', prenom, { rdv: env.LIEN_RDV }), id + '-passage');
  const plan = await planifier(O, email, suivis(props, infos, env, prenom), client.planifies || [], maintenant);

  // Renaud est prévenu de chaque achat, et de ce qu'il doit faire lui-même
  const lignes = [`Achat : ${type}`, `Client : ${esc(nom)} &lt;${esc(email)}&gt;`, `Montant : ${((s.amount_total || 0) / 100).toFixed(2).replace('.', ',')} €`, `Paiement Stripe : ${esc(id)}`];
  if (type === 'cours') lignes.push(`Cours : ${esc(props.COURS_DATE || '(date non transmise)')}`);
  if (type === 'coaching' || type === 'pack' || type === 'passage') lignes.push(env.LIEN_RDV ? 'Il a reçu le lien de prise de rendez-vous.' : 'À faire : lui écrire sous 24 h pour fixer l\'heure.', 'Après la séance : envoyer sa fiche perso, puis node _serveur/apres-coaching.mjs ' + esc(email));
  await O.envoyer(RENAUD, [`[Lab] ${type} : ${nom || email}`, lignes], id + '-alerte');
  return { promo: plan.promo, planifies: plan.cles, coursDate: props.COURS_DATE };
}
