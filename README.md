# Isaxio Lab : lab.isaxio.com

Site d'Isaxio Lab (média et coaching IA). Pages statiques, publiées par GitHub Pages sur **lab.isaxio.com** (fichier `CNAME`).
Tout push sur `main` publie le site en une minute : travailler sur une branche. Tout le site reste en `noindex,nofollow` jusqu'à l'accord écrit de Renaud.

## Les pages

- `/` accueil, `/ia-au-quotidien/` (cours du mercredi, Stripe, CGV, mentions légales, merci) : la page du cours et ses pages légales sont écrites à la main. Le générateur n'y remplit que deux emplacements (`<!--garantie-->`, `<!--places-->`).
- Catalogue, fabriqué à partir de `_content/offres.json` : `/gratuit/`, `/quiz/`, `/kits/`, `/seance/`, `/cadeau/`, `/dirigeants/` (scan en haut, `#scan`), `/equipes/`.
- Brouillons, construits mais liés nulle part et hors `sitemap.xml` : `/cohorte/`, `/soiree/`.
- Kits (`_sources/kits.py`, données dans `_content/kits.json`) : `/kits/`, trois pages produit, `/kits/merci/`, `/kits/retrouver/`, `/kits/fiche-offerte/`. `/boutique/…` renvoie vers `/kits/`. Le contenu payant n'est jamais dans ce dépôt. Le kit « 50 tâches » a sa propre page (`page_taches`), son sommaire et ses 4 fiches offertes dans `_content/kit-taches.json`. `prix: null` affiche {{PRIX}} et bloque la mise en ligne.
- `/cgv/` (`_sources/cgv.py`) : conditions communes à toutes les offres. `/ia-au-quotidien/cgv/` y renvoie.
- Anciennes adresses : une page minimale `noindex` renvoie vers l'accueil (`redirection()` dans `_sources/catalogue.py`). Le contenu retiré le 22/12/2026 est rangé dans `_archives/` (voir son `LISEZ-MOI.md`).

## La source de données

- `_content/offres.json` : une entrée par offre ou ressource. `statut` vaut `live`, `waitlist` ou `draft`. Les cartes de l'accueil et les pages en sortent.
- `_content/videos.json` : section « L'IA expliquée en une minute » de l'accueil, une entrée par vidéo publiée (image 800 × 1000 dans `media/accueil/<fichier>.webp`). Complété tout seul le soir de chaque publication par `lab_videos.py` (dossier du Radar, hors dépôt).
- `_content/quiz.json` : questions, profils, offres recommandées par couloir.
- `_content/config.json` : `FORM_ENDPOINT` (adresse qui reçoit les formulaires, vide = « Écris-moi en privé sur Instagram » à la place), `SCAN_URL` (page de réservation du scan, vide = « Écris-moi en privé »), `GARANTIE` (satisfait ou remboursé, faux tant que Renaud ne l'a pas validée), `PLACES_PAR_MERCREDI` (vide tant qu'aucun plafond n'est fixé), `MEDIATEUR` (nom et site du médiateur de la consommation, affiché dans les CGV s'il est rempli).
- `_content/prix-internes.json` : jamais dans le dépôt (il est public). Un prix ne s'affiche que si `afficher_prix` vaut `true` **et** que `cta_paiement.url` est rempli dans `offres.json`.

Les dossiers qui commencent par `_` ne sont pas servis par GitHub Pages.

## Fabriquer

    python3 _sources/construire.py .          # accueil, catalogue, anciennes adresses, sitemap.xml
    cd _sources && python3 ressources.py ..   # gabarits des PDF, carrousels, images du quiz, image de partage (dans _fabrique/)
    PW=<chemin de playwright> node _sources/rendu.mjs . "<dossier de copie des carrousels>"   # rendu dans media/ressources/

## Contrôler avant de publier

    python3 -m http.server 4391 --bind 127.0.0.1
    python3 _sources/controles.py .                                      # prix, mots interdits, brouillons, noindex, PDF
    python3 _sources/controles.py . --branche                            # idem, sans compter ce qui bloque seulement la mise en ligne
    PW=... node _sources/captures.mjs http://127.0.0.1:4391 _captures / /gratuit/ ...   # captures mobile et ordinateur, liens, ancres
    PW=... node _sources/test-quiz.mjs http://127.0.0.1:4391 _captures  # profils, égalités, clavier

Le formulaire commun (`catalogue.js`) envoie en JSON vers `FORM_ENDPOINT` : `source`, `prenom`, `email`, `nouvelles` (oui ou non), `page`, et selon le cas `profil`, `couloir`, `kit`. Un champ piège invisible écarte les robots.

## Refonte « donner envie » (21/12/2026)

- Blocs de vente : `_sources/vente.py` (bandeau du mois, surligneur `[mots]`, bulles avant / après, simulateurs, aiguillage, clôture sombre, barre mobile), styles `vente.css`, script `vente.js`.
- Dates des cours : une seule source, la page du cours (`DATES_FERMEES` et `LIMITE_JOUR_MEME` dans `ia-au-quotidien/index.html`). Le générateur les lit, le navigateur refait le même calcul : bandeau et pastilles restent à jour. Après avoir fermé un mercredi, relancer `construire.py`.
- Champs de vente dans `offres.json` : `badge`, `recois_carte`, `etiquette`, `titre_surligne`, `bulles`.
- Témoignages : `_content/temoignages.json`. Rien ne s'affiche avant 3 vrais témoignages (avec accord écrit).
- Emails : `_serveur/` (fonction serveur Resend, séquence de bienvenue, boutique). Voir `_serveur/LISEZ-MOI.md`.
- Le modèle de carte cadeau est sorti du site : `_modeles/carte-cadeau-modele.html`.

## Formules et tunnel de vente (22/12/2026)

- Règle d'or des prix : un prix n'apparaît que s'il correspond au lien Stripe en place. Dans `_content/offres.json`, chaque offre a `prix` (la nouvelle grille), `prix_actuel_affiche` (le prix du lien actuel) et `lien_stripe`. Tant que `lien_stripe` est vide, le site affiche `prix_actuel_affiche` (cours 20 €, coaching 59 €, carte cadeau 59 €) ou, sans lien du tout, « Écris-moi en privé pour réserver ». Basculer une offre = coller son lien dans `lien_stripe`, puis `python3 _sources/construire.py .`.
- Nouvelles pages : `/programme/` (4 semaines), `/coaching/` (ex-`/seance/`, qui y renvoie), `/cercle/` (liste d'attente, hors menu), pages merci `/merci/cours|programme|coaching|cadeau/` (noindex, hors plan du site). Fabriquées par `_sources/tunnel.py` et `catalogue.py`.
- Dates du programme : `programme.session.dates_validees` à true pour les afficher (et produire le fichier .ics). Bonus : `programme.bonus.date_limite` (AAAA-MM-JJ), le bonus disparaît tout seul après cette date.
- `programme/infos.json` est lu par le Worker (dates, bonus, lien du passage au pack).
- Contrôles : `controles.py` vérifie aussi la règle d'or, un seul bouton principal par page, les redirections et les pages merci. `test-quiz.mjs` joue les 8 combinaisons profil × couloir (une seule offre recommandée).

## Refonte « vendre mieux » (22/12/2026)

- **Un seul appel principal** : « Cours du mercredi 6 janvier, 12 h, en visio. 1 h, 29 €. Je réserve ». Il mène droit au paiement Stripe pour ce mercredi-là. Il est en haut de l'accueil, après « Ce que tu sauras faire », après le calculateur, en bas de page, et dans la barre fixe sur mobile.
- **La date du premier cours** est dans `_content/config.json` → `PROCHAIN_COURS`. C'est la seule chose à changer. Les mercredis fermés restent dans `ia-au-quotidien/index.html` (`DATES_FERMEES`). Sur la page, un petit script passe tout seul au mercredi suivant.
- **Ressources contre un email** : la checklist voix clonée, celles des pages thème et le résultat du quiz se débloquent avec un prénom, un email et une case de consentement. Une fois débloqué, c'est retenu sur l'appareil (`lab-ok`).
- **Pages** : `/pro/` (scan, mois avec ton équipe, demi-journée, Axio), `/voix-clonee/`, `/donnees/`, `/enfants/`. `/confidentialite/` renvoie vers la section « Données personnelles » des mentions légales.
- **Rendez-vous du scan** : mettre le lien de la page de rendez-vous Google Agenda dans `config.json` → `SCAN_URL`. Tant qu'il est vide, le bouton ouvre un email.
- **Vidéos** : chaque vidéo de `videos.json` a son champ `reel` (lien Instagram). Le Radar (`lab_videos.py`) l'ajoute tout seul aux nouvelles vidéos.

### Emails automatiques (Worker)

- Chaque inscrit (formulaires, et acheteurs qui acceptent les emails) entre dans le segment Resend « General » (`SEGMENT_INSCRITS` dans `wrangler.toml`).
- **Le lundi, 2 jours avant chaque cours ouvert**, la tâche du matin programme un email à tout le segment pour 10 h, heure de Paris. Il contient le lien de désinscription et le paiement direct pour le bon mercredi. Il part une seule fois par cours (clé d'idempotence). Les dates viennent de `programme/infos.json` → `cours`.
- **Les clients du cours** reçoivent un rappel la veille à 18 h, avec le lien Meet.

### Liens de suivi par réseau (Umami, sans cookie)

À mettre dans les bios et les posts, pour voir d'où viennent les visites :

- Instagram : `https://lab.isaxio.com/?utm_source=instagram`
- Facebook : `https://lab.isaxio.com/?utm_source=facebook`
- X : `https://lab.isaxio.com/?utm_source=x`
- TikTok : `https://lab.isaxio.com/?utm_source=tiktok`

Pour une page thème, même principe : `https://lab.isaxio.com/voix-clonee/?utm_source=instagram&utm_campaign=voix-clonee`.

## Méthode, diagnostic et parcours (26/12/2026)

- **La méthode des 3 réflexes** (demander, vérifier, protéger) : textes dans `_content/methode.json`, affichés sur l'accueil, le cours, le programme, le coaching et l'atelier. Dans `quiz.json`, `reflexe` dit lequel travailler en premier selon le profil.
- **Diagnostic** : un seul libellé, `BOUTON_DIAG` dans `catalogue.py`. L'appel principal reste le cours, le diagnostic est le bouton secondaire.
- **Parcours en 4 pas** sur l'accueil : `parcours()` dans `catalogue.py`.
- **Règle des 48 h** : `REPORT` dans `vente.py`, seulement pour le cours et les coachings (`REPORTABLES`), comme dans l'article 4 des CGV.
- **Atelier gratuit** (`/atelier/`) : brouillon, lié nulle part. Pour l'ouvrir : remplir `session.date` et passer `statut` à `live` dans `offres.json`, redéployer le Worker, relancer `construire.py`.

## L'entrée « famille »

- Pages : `/famille/`, `/famille/cycle/`, `/famille/webinaire/`, `/kits/proteger-tes-parents/`. Code dans `_sources/famille.py`, données dans `_content/famille.json`.
- Un prix, une date ou un lien vide ne s'affiche pas. Les remplir dans `_content/famille.json`, puis relancer `construire.py`.
- Formulaires : déployer d'abord le Worker (sources `gratuit-guide`, `famille-cycle`, `famille-webinaire`), puis passer `formulaires_branches` à `true`. Avant cela, `controles.py` bloque la mise en ligne. `controles.py . --branche` vérifie tout le reste.
- `pages_ouvertes` à `true` : le cycle et le webinaire entrent dans le plan du site.
- Guide PDF : `python3 _sources/ressources.py .`, puis `SEUL=guide-ia node _sources/rendu.mjs .`.
- Fin du prix de lancement du kit 50 tâches : remplir `lancement.lien_ensuite` (`_content/kits.json`) et `LIEN_KIT_TACHES_SUITE` (`_serveur/wrangler.toml`), déployer le Worker, puis relancer `construire.py` le 1er février 2027.
