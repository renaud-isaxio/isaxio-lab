// Après un coaching (brief du 22/12/2026, §2.5) : Renaud a envoyé la fiche perso, ce script envoie l'offre de passage au pack.
// Seulement si le lien Stripe du passage au pack existe (offres.json, passage-pack.lien_stripe, publié dans programme/infos.json).
// Usage : RESEND_API_KEY=… node _serveur/apres-coaching.mjs adresse@client.fr [Prénom]
import { outils, textes } from './achats.js';
const [, , email, prenom = ''] = process.argv;
if (!email || !process.env.RESEND_API_KEY) { console.log('Usage : RESEND_API_KEY=… node _serveur/apres-coaching.mjs adresse@client.fr [Prénom]'); process.exit(1); }
const infos = await (await fetch('https://lab.isaxio.com/programme/infos.json')).json();
const pa = infos.passage_pack || {};
if (!pa.lien) { console.log('Pas encore de lien Stripe pour le passage au pack : rien envoyé. Renaud doit d\'abord le créer.'); process.exit(0); }
const O = outils(process.env);
const r = await O.api('GET', '/contacts/' + encodeURIComponent(email.toLowerCase()));
const pr = r.status === 404 ? {} : ((await r.json()).properties || {});
const v = (k) => { const x = pr[k]; return String((x && typeof x === 'object' ? x.value : x) || ''); };
if (/pack|passage/.test(v('ACHATS'))) { console.log('Ce client a déjà le pack : rien envoyé.'); process.exit(0); }
await O.envoyer(email, textes('apres-coaching', prenom || v('PRENOM'), { prix: pa.prix, lien: pa.lien }), 'apres-coaching-' + email);
console.log('Offre du pack envoyée à', email);
