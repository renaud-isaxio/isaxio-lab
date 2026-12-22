# Archives du manifeste (retiré de lab.isaxio.com le 22/12/2026)

Décision de Renaud et Karim du 21/12 : le manifeste quitte lab.isaxio.com et aura plus tard son propre site.
Tout ce qui lui était propre est rangé ici, hors du site publié (les dossiers qui commencent par `_` ne sont pas servis par GitHub Pages).

- `manifeste-source.html` : le texte d'origine du manifeste (source de vérité, jamais modifié).
- `manifeste-index.html` : la page /manifeste/ telle qu'elle était publiée.
- `regles-index.html` : la page /regles/ (page à imprimer, formulaire de signature).
- `media/` : le PDF des 10 règles, l'image carrée 1080 et l'aperçu.
- `fabrique/` : les gabarits HTML de ces deux fichiers.
- `generateur/` : `construire.py`, `catalogue.py` et `ressources.py` tels qu'ils étaient avant le retrait (picto des règles, mise en page du manifeste, bloc des règles, compteur de signatures).
- `serveur/compter-signatures.mjs` : le compteur de signataires (SOURCE = regles dans Resend).

Les adresses /manifeste/ et /regles/ renvoient vers l'accueil. Quand le site du manifeste existera, remplacer la cible de la redirection
(`redirection()` dans `_sources/catalogue.py`) par sa nouvelle adresse.
