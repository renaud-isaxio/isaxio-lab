# Séquence de bienvenue (Resend, automatisation « Bienvenue Isaxio Lab »)

Version du 22/12/2026 (brief « sans manifeste », §6). Source exacte des textes : `sequence-sans-manifeste.mjs` (qui met aussi à jour les modèles dans Resend).
Déclencheur : l'événement `lab.inscription`. Elle ne part qu'une fois par personne : aux inscriptions suivantes, `formulaires.js` envoie seulement la ressource demandée (banc d'essai : `test-formulaires.mjs`). Email 1 tout de suite, email 2 à J+2, email 3 à J+5. Expéditeur « Renaud · Isaxio Lab » <renaud@isaxio.com>, lien de désinscription en bas.

## Email 1 · Ta ressource est là
> Salut {{PRENOM}},
> Voilà ce que tu as demandé, {{RESSOURCE_NOM}} : {{RESSOURCE_LIEN}}
> Tu viens de faire le premier pas, et c'est le plus dur. La plupart des gens en restent à « il faudrait que je m'y mette ».
> Une question ? Réponds simplement à cet email, c'est Renaud qui lit.
> Renaud et Karim, Isaxio Lab

## Email 2 · Le réflexe qui change tout
> Salut {{PRENOM}},
> Un réflexe évite presque toutes les galères avec l'IA : elle peut se tromper, avec beaucoup d'assurance. Une date, une loi, un chiffre inventé, dit sur un ton très sûr.
> Donc pour tout ce qui compte (argent, santé, papiers, travail), tu vérifies.
> Petit exercice pour aujourd'hui : demande-lui quelque chose que tu connais par cœur, ton métier, ta ville, ton sport. Et regarde où elle se trompe. Tu vas voir, ça rassure, et ça rend beaucoup plus fort.
> Renaud

## Email 3 · Une heure, et tu ne passes plus à côté
> Salut {{PRENOM}},
> Si tu veux vraiment prendre l'IA en main, sans y passer tes soirées, on fait un cours d'une heure le mercredi midi, en visio. Pour débutants, sans rien installer. 29 €.
> En une heure : comment poser une bonne question, à quoi ça sert vraiment au quotidien et au travail, et comment repérer les erreurs et les arnaques.
> Les prochaines dates : lab.isaxio.com/ia-au-quotidien/
> Et si tu préfères une séance rien que pour toi, ou si c'est pour ton entreprise, réponds à cet email.
> Renaud

Si la garantie est validée : ajouter à l'email 3 « Et si l'heure ne t'apporte rien, on te rembourse. » (`GARANTIE = true` dans le script, puis le relancer).
