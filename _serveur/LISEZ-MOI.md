# Emails du Lab avec Resend (brief du 21/12/2026, §8)

Le dossier `_serveur/` n'est pas publié par GitHub Pages (il commence par `_`). Aucune clé ici.

- `formulaires.js` : la fonction serveur. Elle reçoit les formulaires, vérifie l'origine (lab.isaxio.com), le champ piège, l'email, le consentement et la limite par adresse IP, puis crée le contact dans Resend avec ses propriétés (PRENOM, SOURCE, PROFIL, COULOIR, KIT, INSCRIPTION, RESSOURCE_NOM, RESSOURCE_LIEN, RESSOURCE_LIEN_2) et envoie l'événement `lab.inscription`.
- `sequence-bienvenue.md` : les 3 emails à poser dans l'automatisation « Bienvenue » de Resend (déclencheur : événement `lab.inscription`, puis attente 2 jours, puis attente 3 jours).
- `compter-signatures.mjs` : compte les signataires du manifeste (SOURCE = regles).

## Ce qu'il reste à faire, dans l'ordre

1. Renaud : créer le compte Resend, vérifier le domaine d'envoi (isaxio.com ou un sous-domaine) en ajoutant les enregistrements DNS chez le registrar, créer une clé d'API limitée à l'envoi et aux contacts.
2. Renaud : choisir l'hébergement de la fonction (Supabase Edge Function s'il a un projet Supabase, sinon Cloudflare Worker) et dire s'il veut une double confirmation (par défaut : non, case de consentement obligatoire non cochée).
3. Claude : déployer la fonction avec la clé en secret, créer les propriétés de contact et l'automatisation, tester avec l'adresse de Renaud.
4. Claude : mettre l'adresse de la fonction dans `FORM_ENDPOINT` (`_content/config.json`), reconstruire, ajouter le paragraphe ci-dessous aux mentions légales, tester chaque formulaire.

## Paragraphe prévu pour les mentions légales (à ajouter seulement au branchement)

> **Les emails d'Isaxio Lab.** Quand tu laisses ton prénom et ton email sur lab.isaxio.com (signature du manifeste, fiche du quiz, liste d'attente des kits, ressources gratuites), ils sont gérés avec Resend, notre outil d'envoi d'emails. Ils servent à t'envoyer ce que tu as demandé, puis quelques emails d'Isaxio Lab, avec ton accord (case à cocher). On les garde jusqu'à ta désinscription. Pour te désinscrire, clique sur le lien en bas de n'importe quel email, ou écris à renaud@isaxio.com.
