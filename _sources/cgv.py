"""/cgv/ : les conditions de vente de toutes les offres (brief du 24/12/2026, §8.5). Les prix viennent d'offres.json et de kits.json.
Texte à faire relire (voir A-VALIDER-renaud.md). MEDIATEUR dans config.json : nom, adresse et site du médiateur. Vide = la phrase d'attente des CGV reste affichée (choix de Renaud du 24/12/2026, non bloquant)."""
import kits as KT
VERSION = "26 décembre 2026"


def fabrique(R, K, ecris, offres, CFG, D, SITE):
    o = {x["id"]: x for x in offres}
    p = lambda i: K.prix_texte(o[i])
    nb = K.NBSP
    lignes = [("Le cours du mercredi midi, une séance d'une heure", p("cours-mercredi")), ("Le programme de 4 semaines", p("programme")), ("Un coaching individuel d'une heure", p("coaching")),
              ("Le pack de 3 coachings", p("pack-coaching")), ("La carte cadeau", p("cadeau"))] + [("Le kit « " + k["nom"] + " »", f'{KT.prix(k)} €') for k in D["kits"]] + [("Le pack de 3 kits", f'{D["pack"]["prix"]} €')]
    tableau = "".join(f"<tr><td>{K.T(a)}</td><td>{K.T(b)}{nb}TTC</td></tr>" for a, b in lignes if b)
    mail = '<a href="mailto:renaud@bertrandconseil.com">renaud@bertrandconseil.com</a>'
    med = K.T(CFG.get("MEDIATEUR") or "Ses coordonnées seront indiquées ici.")
    # Le Cercle : article affiché seulement quand les inscriptions sont ouvertes (texte à faire relire avant, voir A-VALIDER-renaud.md)
    cercle = "" if CFG["CERCLE"]["etat"] == "liste_attente" else f'''
    <h2 id="cercle">5 bis. Le Cercle Isaxio, par abonnement</h2>
    <p><b>Ce que tu achètes.</b> Un accès personnel à une communauté en ligne, hébergée sur la plateforme Circle, avec le contenu de ta formule{nb}: «{nb}Essentiel{nb}» ou «{nb}Pro{nb}», décrites sur <a href="../cercle/">la page du Cercle</a>. Les dates des lives peuvent changer, tu es alors prévenu dans le Cercle.</p>
    <p><b>Les prix.</b> Essentiel{nb}: 29{nb}€ par mois ou 290{nb}€ par an. Pro{nb}: 899{nb}€ par an. Prix fondateur de l'Essentiel{nb}: 19{nb}€ par mois ou 190{nb}€ par an, pour les 50 premiers membres et au plus tard jusqu'au 31 janvier 2027 à 23{nb}h{nb}59 (heure de Paris). Un membre fondateur garde ce prix tant que son abonnement reste actif. S'il l'arrête puis revient, le prix du moment s'applique. Les participants du programme de 4 semaines de février 2027 gardent droit au prix fondateur après cette date, dès la fin de leur programme.</p>
    <p><b>La durée.</b> L'abonnement est mensuel ou annuel, selon ton choix. Il est payé d'avance et se renouvelle automatiquement pour la même durée. Pour un abonnement annuel, le vendeur te rappelle par email, entre trois mois et un mois avant l'échéance, que tu peux ne pas le renouveler.</p>
    <p><b>L'arrêt.</b> Tu peux arrêter à tout moment, en ligne, depuis la partie facturation de ton compte Circle, ou en écrivant à {mail}. L'arrêt prend effet à la fin de la période déjà payée. Tu gardes ton accès jusque-là.</p>
    <p><b>La rétractation.</b> Tu as 14 jours après ton inscription pour changer d'avis. Si tu as demandé à entrer dans le Cercle tout de suite, le vendeur peut garder une part du prix correspondant aux jours déjà écoulés.</p>
    <p><b>La vie du Cercle.</b> Les replays, les kits et les échanges sont réservés aux membres. Le vendeur peut suspendre l'accès d'un membre qui ne respecte pas les règles du Cercle, après l'avoir prévenu.</p>'''
    corps = f'''
  <section class="page o-couv legal-p">
    <h1 class="titre">Conditions générales de vente</h1>
    <p class="note" style="margin-top:16px">Version du {VERSION}. Elle remplace celle du 24 décembre 2026.</p>
    <h2>1. Qui vend</h2>
    <p>Les offres d'Isaxio Lab sont vendues par <b>Bertrand Conseil</b>, SAS au capital de 100{nb}€, dont le siège est au 14 rue Bausset, 75015 Paris, immatriculée au Registre national des entreprises sous le numéro SIREN 935 037 606, TVA intracommunautaire FR94 935 037 606. Ci-après «{nb}le vendeur{nb}».</p>
    <p>Contact{nb}: {mail}, téléphone +33 6 27 18 77 22.</p>
    <p>Ces conditions s'appliquent à tout achat fait depuis lab.isaxio.com. Payer vaut acceptation de ces conditions. Les offres sur devis pour les entreprises ont leurs propres conditions, jointes au devis.</p>
    <h2>2. Les offres et les prix</h2>
    <table>{tableau}</table>
    <p>Les prix sont en euros, toutes taxes comprises, avec la TVA française de 20{nb}%. Le prix qui s'applique est celui affiché au moment du paiement. Une facture t'est envoyée par email.</p>
    <h2>3. La commande et le paiement</h2>
    <p>Tu choisis ton offre, tu acceptes ces conditions, puis tu paies en ligne avec Stripe. La commande est ferme quand le paiement est accepté. Le vendeur n'a jamais accès à tes données bancaires. Tu reçois une confirmation par email.</p>
    <h2>4. Les cours, le programme et les coachings</h2>
    <p>Ils ont lieu en direct, en visioconférence sur Google Meet, aux dates choisies ou affichées sur la page de l'offre (heure de Paris). Il te faut un ordinateur, une tablette ou un téléphone, et une connexion internet. Une réservation vaut pour une personne.</p>
    <p>Hors droit de rétractation, tu peux reporter une séance de cours ou de coaching, ou demander son remboursement, jusqu'à <b>48 heures avant</b>. Passé ce délai, ou en cas d'absence, la séance reste due. Une séance manquée du programme n'est pas remboursée.</p>
    <p>Le programme comprend l'accès aux kits, aux mêmes conditions d'usage que celles de l'article 5.</p>
    <p>Si le vendeur annule une séance, tu choisis entre un report et le remboursement de cette séance.</p>
    <p>La carte cadeau donne droit à une heure de coaching pour la personne de ton choix. Elle est valable 12 mois.</p>
    <h2 id="kits">5. Les kits numériques</h2>
    <p><b>Ce que tu achètes.</b> Un accès personnel à un kit en ligne{nb}: des fiches, des textes à copier et, selon le kit, un fichier à télécharger (un tableur pour le kit budget, les 50 prompts pour le kit 50 tâches). Tu peux l'imprimer pour toi. Il te faut un navigateur récent, une adresse email et un compte, même gratuit, chez l'assistant IA de ton choix. Cet assistant n'est pas fourni par le vendeur.</p>
    <p><b>La livraison.</b> Elle se fait tout de suite après le paiement, par un lien personnel envoyé à l'adresse email utilisée pour payer. Tu peux demander un nouveau lien sur <a href="../kits/retrouver/">la page «{nb}Retrouver mes kits{nb}»</a>. L'accès est ouvert au moins deux ans après l'achat. Si le vendeur devait fermer l'espace en ligne ensuite, il te préviendrait par email pour que tu puisses garder une copie.</p>
    <p><b>Pas de rétractation après l'accès.</b> Avant de payer, tu coches deux cases{nb}: tu demandes l'accès immédiat, et tu reconnais perdre ton droit de rétractation (article L221-28, 13° du Code de la consommation). L'email de livraison confirme cet accord. Sans cet accord, tu gardes 14 jours pour changer d'avis.</p>
    <p><b>Ce que tu peux en faire.</b> Le kit est réservé à ton usage personnel et à celui de ton foyer. Tu peux utiliser librement les textes que tu crées avec. Tu ne peux ni revendre le kit, ni le publier, ni partager ton lien ou ta copie. Ton adresse email est inscrite sur tes fiches. Le vendeur peut repérer un usage inhabituel et te contacter.</p>
    {cercle}
    <h2>6. Le droit de rétractation pour les autres offres</h2>
    <p>Tu as <b>14 jours</b> après ton achat pour changer d'avis, sans te justifier. Écris à {mail}. Tu es remboursé par le même moyen de paiement, dans les 14 jours suivant ta demande.</p>
    <p>Si une séance a lieu avant la fin de ce délai, tu demandes expressément qu'elle soit assurée à cette date. Une séance entièrement assurée ne donne plus droit à rétractation. Si le programme a commencé, tu paies seulement les séances déjà assurées.</p>
    <div class="boite form-r"><p><b>Formulaire de rétractation</b> (à renvoyer seulement si tu veux te rétracter)</p>
    <p>À l'attention de Bertrand Conseil, 14 rue Bausset, 75015 Paris, {mail}.</p>
    <p>Je vous notifie ma rétractation du contrat portant sur{nb}: ……<br>Commandé le{nb}: ……<br>Nom{nb}: ……<br>Adresse email utilisée pour le paiement{nb}: ……<br>Date{nb}: ……</p></div>
    <h2>7. Les garanties légales</h2>
    <p>Pour les contenus et services numériques, tu bénéficies de la garantie légale de conformité pendant deux ans à compter de la fourniture (articles L224-25-1 et suivants du Code de la consommation). Si un kit ne s'ouvre pas ou ne correspond pas à sa description, le vendeur le corrige sans frais et sans retard injustifié. Si ce n'est pas possible, tu peux demander une baisse du prix ou un remboursement. Tu bénéficies aussi de la garantie des vices cachés (articles 1641 à 1649 du Code civil).</p>
    <h2>8. La responsabilité</h2>
    <p>Les cours et les kits donnent des repères généraux. Ils ne remplacent pas le conseil d'un professionnel du droit, de la santé ou de la finance. Les assistants IA évoluent vite et se trompent parfois. Vérifie toujours une réponse importante avant de t'en servir. Aucun résultat précis n'est promis.</p>
    <h2>9. La propriété intellectuelle</h2>
    <p>Les contenus des cours, du programme et des kits appartiennent à Bertrand Conseil. Ils sont réservés à ton usage personnel. Les séances ne peuvent pas être enregistrées ou diffusées sans l'accord du vendeur.</p>
    <h2>10. Tes données personnelles</h2>
    <p>Elles servent à gérer ton achat, à te livrer et à te répondre. Le détail et tes droits sont dans les <a href="../ia-au-quotidien/mentions-legales/#donnees">mentions légales et données personnelles</a>.</p>
    <h2>11. Réclamation et médiation</h2>
    <p>Écris d'abord au vendeur, on cherche une solution ensemble. Si le désaccord persiste, tu peux recourir gratuitement à un médiateur de la consommation. {med}</p>
    <h2>12. Le droit applicable</h2>
    <p>Ces conditions sont soumises au droit français. Si tu habites dans un autre pays de l'Union européenne, tu gardes les protections obligatoires de ton pays. À défaut de solution amiable, le litige est porté devant les tribunaux désignés par la loi.</p>
  </section>'''
    ecris("/cgv/", "Conditions générales de vente · Isaxio Lab", "Les conditions de vente des cours, du programme, des coachings et des kits d'Isaxio Lab.", corps,
          css=".legal-p{max-width:900px}.legal-p .titre{font-size:clamp(34px,6vw,72px)}.legal-p h2{font-weight:850;font-stretch:84%;font-size:clamp(24px,2.6vw,32px);line-height:1.1;margin:40px 0 10px}.legal-p p{font-size:18px;line-height:1.5;margin-top:10px}.legal-p a{color:var(--red2)}.legal-p table{width:100%;border-collapse:collapse;margin:8px 0}.legal-p td{border-top:2px solid var(--ink);padding:10px 12px 10px 0;font-size:17px;font-weight:600}.legal-p td:last-child{text-align:right;white-space:nowrap;padding-right:0}.form-r{padding:20px;margin-top:18px;box-shadow:none}")
    K.redirection(R, "/ia-au-quotidien/cgv/", "/cgv/")
