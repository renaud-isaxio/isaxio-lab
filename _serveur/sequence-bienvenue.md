# Séquence de bienvenue (Resend, automatisation « Bienvenue »)

Déclencheur : l'événement `lab.inscription`, envoyé par la fonction serveur après chaque inscription.
Expéditeur : « Renaud · Isaxio Lab » <renaud@isaxio.com>. Réponse à : renaud@isaxio.com. Texte simple, lien de désinscription en bas de chaque email.
Les variables entre doubles accolades sont des propriétés du contact posées par la fonction serveur (PRENOM, RESSOURCE_NOM, RESSOURCE_LIEN). Vérifier dans l'éditeur Resend la syntaxe exacte des variables avant d'enregistrer.

Textes de la fiche §0.6 (fiches produits du 20/12), relus pour la voix : sens inchangé.

## Email 1, tout de suite

Objet : Ta ressource est là

> Salut {{PRENOM}},
>
> Voilà ce que tu as demandé, {{RESSOURCE_NOM}} : {{RESSOURCE_LIEN}}
>
> Une chose avant de filer. Personne n'est en retard avec l'IA. Tout le monde découvre en même temps, même ceux qui font semblant de tout savoir.
>
> Si tu as une question, réponds simplement à cet email. C'est Renaud qui lit.
>
> À bientôt,
> Renaud et Karim, Isaxio Lab

Variante liste d'attente des kits (SOURCE = kits) : remplacer la deuxième phrase par
> Merci, tu es sur la liste d'attente du kit {{KIT}}. Je te préviens dès qu'il sort.

Variante quiz : ajouter sous le lien « Et les 10 règles : {{RESSOURCE_LIEN_2}} ».

## Email 2, deux jours plus tard

Objet : La règle qui change tout

> Salut {{PRENOM}},
>
> Sur les dix règles de notre manifeste, il y en a une qui évite presque toutes les galères : l'IA se trompe avec aplomb.
>
> Elle peut t'inventer une date, une loi, un chiffre, avec un ton très sûr. Donc pour tout ce qui compte (argent, santé, papiers, travail), tu vérifies.
>
> Un petit exercice pour aujourd'hui : demande-lui quelque chose que tu connais très bien, ton métier, ta ville, ton club de sport. Et regarde où elle se trompe. Tu vas voir, ça rassure.
>
> Renaud

## Email 3, cinq jours plus tard

Objet : Une heure, un mercredi midi

> Salut {{PRENOM}},
>
> Si tu veux aller plus loin sans y passer tes soirées, on fait un cours d'une heure le mercredi de 12 h à 13 h, en visio. Pour débutants, rien à installer. 20 €.
>
> On y voit comment poser une bonne question, à quoi ça sert vraiment au quotidien, et comment repérer les erreurs et les arnaques.
>
> Les dates sont ici : https://lab.isaxio.com/ia-au-quotidien/
>
> Et si tu préfères une séance rien que pour toi, ou si c'est pour ton entreprise, réponds-moi, on regarde ensemble.
>
> Renaud
