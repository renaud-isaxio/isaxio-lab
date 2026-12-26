# Emails du Lab avec Resend (brief du 21/12/2026, §8)

Le dossier `_serveur/` n'est pas publié par GitHub Pages (il commence par `_`). Aucune clé ici.

- `formulaires.js` : la fonction serveur. Elle reçoit les formulaires, vérifie l'origine (lab.isaxio.com), le champ piège, l'email, le consentement et la limite par adresse IP, puis crée le contact dans Resend avec ses propriétés (PRENOM, SOURCE, PROFIL, COULOIR, KIT, INSCRIPTION, RESSOURCE_NOM, RESSOURCE_LIEN, RESSOURCE_LIEN_2) et envoie l'événement `lab.inscription`.
- `sequence-bienvenue.md` : les 3 emails à poser dans l'automatisation « Bienvenue » de Resend (déclencheur : événement `lab.inscription`, puis attente 2 jours, puis attente 3 jours).
- `sequence-sans-manifeste.mjs` : met à jour et republie les 3 modèles de la séquence (version du 22/12/2026), ou envoie un essai des 3 emails à une adresse. Le compteur de signatures est rangé dans `_archives/manifeste/serveur/`.

## État (21/12/2026) : branché et en ligne

- Domaine isaxio.com vérifié dans Resend (compte « isaxio », Irlande, sans suivi des clics ni des ouvertures). DNS chez PlanetHoster (N0C) : TXT resend._domainkey, CNAME send et rsend.
- Fonction : Cloudflare Worker `lab-isaxio-formulaires`, adresse https://lab-isaxio-formulaires.isaxio.workers.dev (compte Cloudflare de Renaud). Secret RESEND_API_KEY posé côté Cloudflare.
- Clé Resend « lab-isaxio-formulaires » sur le Mac de Renaud : `~/.config/isaxio/resend.env` (jamais dans le dépôt).
- Resend : 9 propriétés de contact, 3 modèles publiés (lab-bienvenue-1, -2, -3, avec lien de désinscription), automatisation « Bienvenue Isaxio Lab » activée (événement lab.inscription, email 1 tout de suite, email 2 à J+2, email 3 à J+5). Installée par `installer-resend.mjs` (à ne pas relancer : elle recréerait tout en double).
- `FORM_ENDPOINT` rempli dans `_content/config.json`, mentions légales complétées.

## Boutique (21/12/2026) : routes prêtes, rien en vente
- `boutique.js` : `/stripe` (webhook Stripe signé, emails d'achat, contact Resend) et `/telecharger` (PDF privé, lien HMAC de 7 jours).
- Secrets Cloudflare : RESEND_API_KEY, LIENS_SECRET (posé, copie dans ~/.config/isaxio/liens.env), STRIPE_WEBHOOK_SECRET (à poser par Renaud).
- Variables `LIEN_GUIDE`, `LIEN_KIT`, `LIEN_CADEAU` dans wrangler.toml : identifiants plink_… des liens Stripe (sinon le produit est reconnu au montant).
- PDF payants dans `prive/` (ignoré par git). `installer-boutique-resend.mjs` déjà lancé une fois (relançable sans doublon). `livrer-kit.mjs` pour le 19/02/2027.

## Kits (24/12/2026) : espace privé, prêt sur la branche `boutique-kits`
- `espace.js` : `/espace/…` (lien personnel par email, session de 30 jours, kits, tableur, « Retrouver mes kits »), livraison après paiement et emails J0, J+2, J+5, J+10. J+5 et J+10 seulement si la case facultative est cochée.
- Le programme 4 semaines ouvre aussi tous les kits, dont « 50 tâches » (`kits-programme` dans espace.js : y ajouter chaque nouveau kit).
- Partage suspect : Renaud reçoit une alerte, l'accès n'est jamais coupé tout seul.
- Contenu : `prive/kits/` (ignoré par git), fabriqué par `fabrique.py` dans `07 - Coaching/10 - Kits/sources`. À relancer avant un déploiement si un kit change.
- Kit « 50 tâches » : `python3 fabrique_taches.py` puis `node pdf.mjs` dans `07 - Coaching/10 - Kits/sources/50-taches` (crée `prive/kits/taches.json` et `50-prompts.docx`, et le PDF maître privé). À lancer AVANT `wrangler deploy`, sinon le kit payé ne s'ouvre pas. Lien Stripe : `LIEN_KIT_TACHES`.
- Mise en service, dans l'ordre : `npx wrangler d1 create lab-isaxio-kits`, coller `database_id` dans wrangler.toml, `npx wrangler d1 migrations apply lab-isaxio-kits --remote`, remplir les 4 `LIEN_…` des kits, `npx wrangler deploy`, puis mettre le site en ligne.
- Bancs : `node test-espace.mjs` et `node test-paiements.mjs` (aucun envoi réel).
- `RESEND_URL`, `BASE_ESPACE` et `ORIGINE_SITE` ne servent qu'aux essais locaux (`.dev.vars`).

## Mettre à jour

- Modifier la fonction : éditer `formulaires.js`, puis `cd _serveur && npx wrangler deploy`.
- Modifier un email : dans Resend, Templates, puis Publish.
- Compter les signatures : `set -a; . ~/.config/isaxio/resend.env; set +a; node _serveur/compter-signatures.mjs`.

## Historique : ce qui était prévu

1. Renaud : créer le compte Resend, vérifier le domaine d'envoi (isaxio.com ou un sous-domaine) en ajoutant les enregistrements DNS chez le registrar, créer une clé d'API limitée à l'envoi et aux contacts.
2. Renaud : choisir l'hébergement de la fonction (Supabase Edge Function s'il a un projet Supabase, sinon Cloudflare Worker) et dire s'il veut une double confirmation (par défaut : non, case de consentement obligatoire non cochée).
3. Claude : déployer la fonction avec la clé en secret, créer les propriétés de contact et l'automatisation, tester avec l'adresse de Renaud.
4. Claude : mettre l'adresse de la fonction dans `FORM_ENDPOINT` (`_content/config.json`), reconstruire, ajouter le paragraphe ci-dessous aux mentions légales, tester chaque formulaire.

## Paragraphe prévu pour les mentions légales (à ajouter seulement au branchement)

> **Les emails d'Isaxio Lab.** Quand tu laisses ton prénom et ton email sur lab.isaxio.com (fiche du quiz, liste d'attente des kits, ressources gratuites), ils sont gérés avec Resend, notre outil d'envoi d'emails. Ils servent à t'envoyer ce que tu as demandé, puis quelques emails d'Isaxio Lab, avec ton accord (case à cocher). On les garde jusqu'à ta désinscription. Pour te désinscrire, clique sur le lien en bas de n'importe quel email, ou écris à renaud@isaxio.com.

## Formules et tunnel (22/12/2026) : emails après achat

- `achats.js` : emails après le paiement du cours, du programme, d'un coaching, du pack et du passage au pack (confirmation, lien Meet, questionnaire, lien de rendez-vous). Suivis programmés dans Resend : récap le lendemain du cours (9 h 30), rappel du bonus à J+3 (s'il est encore valable), rappel la veille de chaque live du programme (18 h). Un client qui a acheté le programme ne reçoit plus les relances du programme (elles sont annulées).
- Resend programme 30 jours au plus : la tâche planifiée du Worker (chaque matin à 7 h UTC, `[triggers]` dans wrangler.toml) rattrape les suivis plus lointains. Propriétés de contact : ACHATS, COURS_DATE, PROMO_IDS, PLANIFIES, FORMULE.
- Reconnaissance du produit : par l'identifiant du lien Stripe (LIEN_COURS, LIEN_PROGRAMME, LIEN_COACHING, LIEN_PACK, LIEN_PASSAGE dans wrangler.toml), sinon par la date du mercredi (`client_reference_id`), sinon par le montant (99 € avec prénom du bénéficiaire = carte cadeau, sans = coaching).
- Liens à donner : LIEN_MEET, LIEN_GROUPE, LIEN_RDV, LIEN_FICHE_COURS. Vides = l'email dit « je t'envoie le lien » et Renaud est prévenu.
- Après un coaching : envoyer la fiche perso, puis `RESEND_API_KEY=… node _serveur/apres-coaching.mjs adresse@client.fr` (offre du pack, seulement si son lien Stripe existe).
- Le Cercle : formulaire `source=cercle` avec FORMULE (essentiel ou pro). Compter : `RESEND_API_KEY=… node _serveur/compter-cercle.mjs`.
- Banc d'essai sans rien envoyer : `node _serveur/test-paiements.mjs` (8 paiements simulés et signés, plus la tâche du matin).
