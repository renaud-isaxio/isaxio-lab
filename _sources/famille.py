#!/usr/bin/env python3
"""L'entrée « famille » (brief du 27/12/2026) : /famille/, /famille/cycle/, /famille/webinaire/, /kits/proteger-tes-parents/.
Données dans _content/famille.json. Un prix, une date ou un lien pas encore décidé ne s'affiche jamais : les repères {{…}} restent dans les données."""
import datetime as dt
import json
import re
import kits as KT
import vente as V

D = {}
# lecteurs de 60 ans et plus : aucun texte à lire sous 18 px sur ces pages
CSS = (".carte .pro,.carte li,.note,.preuve,.fx .coche,.kit-suite small,.encart-k small,.fx .erreur,.report{font-size:18px}"
       ".fx label,.fx legend,.carte .btn,.lien-lettre{font-size:16px}.fm-t{margin-top:clamp(28px,4vw,48px)}.fm-suite{margin-top:18px}"
       ".fx-apercu{border:3px dashed var(--ink);border-radius:10px;padding:12px 14px;font-size:18px;font-weight:650}")


def charge(R):
    D.clear()
    D.update(json.load(open(R + "/_content/famille.json", encoding="utf-8")))


def en_attente():
    """Ce qui attend une décision de Renaud (lu par controles.py)."""
    c = D["cycle"]
    return [n for n, v in (("prix du cycle", c["prix"]), ("lien Stripe du cycle", c["lien_stripe"]), ("créneau du cycle", c["creneau"]), ("dates du cycle", c["dates"]),
                           ("taille du groupe du cycle", c["places"]), ("date du webinaire", D["webinaire"]["date"])) if not v]


def quand(K, d):
    """« Mardi 2 mars 2027 à 18 h 30 ». Le format AAAA-MM-JJTHH:MM est obligatoire."""
    try:
        t = dt.datetime.strptime(d, "%Y-%m-%dT%H:%M")
    except ValueError:
        raise SystemExit(f"_content/famille.json : date « {d} » illisible, écris par exemple 2027-03-02T18:30")
    return K.date_fr(d).capitalize() + f" à {t.hour}{K.NBSP}h" + (f"{K.NBSP}{t.minute:02d}" if t.minute else "")


def sante(h):
    """La séance 4 prépare un rendez-vous médical : le réflexe « Protéger » le dit autrement sur cette page."""
    n, k = re.subn(r"Tes mots de passe, ta santé, tes numéros de carte(\s*): tu ne les donnes jamais à une IA\.", r"Tes mots de passe et tes numéros\1: jamais. Pour la santé, seulement le nécessaire, sans ton nom.", h)
    if not k: raise SystemExit("famille.py : la phrase du réflexe « Protéger » a changé dans methode.json, à revoir ici")
    return n


def liste_dates(K, l):
    """« 6, 13, 20 et 27 mars 2027 » quand tout tient dans le même mois, sinon les dates complètes."""
    if len({d[:7] for d in l}) == 1 and len(l) > 1:
        j = [K.date_fr(d).split(" ")[0] + " " + K.date_fr(d).split(" ")[1] for d in l]
        noms = {x.split(" ")[0] for x in j}
        if len(noms) == 1:
            nums = [x.split(" ")[1] for x in j]
            return "les " + noms.pop() + "s " + ", ".join(nums[:-1]) + " et " + nums[-1] + " " + " ".join(K.date_fr(l[0]).split(" ")[2:])
    return ", ".join(quand(K, d) for d in l)


def ouvert():
    return bool(D["cycle"]["prix"] and D["cycle"]["lien_stripe"])


def bon():
    """Le bon dédié ne s'affiche qu'une fois le prix du cycle validé."""
    return D["cycle"]["bon_cadeau"] if D["cycle"]["prix"] else ""


def passees():
    """Dates déjà passées : à remplacer (lu par controles.py)."""
    m = dt.datetime.now().strftime("%Y-%m-%dT%H:%M")
    return [d for d in D["cycle"]["dates"][:1] + [D["webinaire"]["date"]] if d and d < m]


def carte(K, badge, titre, texte, href, bouton, evt, FL, prix=""):
    p = f'<span class="prix-p">{K.T(prix)}</span>' if prix else ""
    return f'''<article class="boite carte" data-m>
          <div class="haut-c"><span class="badge">{K.T(badge)}</span>{p}</div>
          <h3>{K.T(titre)}</h3>
          <p class="pro">{K.T(texte)}</p>
          <div class="bas"><a class="btn" href="{href}" data-umami-event="famille-{evt}">{K.T(bouton)} {FL}</a></div>
        </article>'''


def accueil(K, FL, prix_cadeau):
    """Accueil, juste après les formules."""
    return f'''
  <section class="page bloc" id="famille" data-bloc>
    {V.etiquette("Pour ta famille")}
    <h2 class="t2" data-m>{V.surligne(K.typo("C'est pour tes parents [ou tes grands-parents] ?"))}</h2>
    <p class="chapo" data-m style="margin-top:18px">{K.T("À leur rythme, sans jargon. Et quelques réflexes pour ne pas se faire avoir au téléphone.")}</p>
    <div class="actions" data-m><a class="btn clair" href="voix-clonee/" data-umami-event="accueil-famille-voix">{K.T("La checklist voix clonée (gratuit)")}</a><a class="btn clair" href="cadeau/" data-umami-event="accueil-famille-cadeau">{K.T("Offrir la carte cadeau" + (" · " + prix_cadeau if prix_cadeau else ""))}</a><a class="btn" href="famille/" data-umami-event="accueil-famille">{K.T("Découvrir l'IA en famille")} {FL}</a></div>
  </section>
'''


def encart_voix(K, rc, FL):
    """Sous le vote « Protéger tes parents » de la checklist voix clonée."""
    web = (f' · <a href="{rc}famille/webinaire/" data-umami-event="voix-webinaire">{K.T("M" + chr(39) + "inscrire au webinaire gratuit")}</a>' if D["webinaire"]["date"] else "")
    return f'''<div class="kit-suite"><p>{K.T("Tu veux aider tes parents avec l'IA ?")}<small><a href="{rc}cadeau/" data-umami-event="voix-cadeau">{K.T("Leur offrir une heure avec la carte cadeau")}</a>{web}</small></p><a class="btn clair" href="{rc}famille/" data-umami-event="voix-famille">{K.T("L'IA en famille")} {FL}</a></div>'''


def faq(K, questions):
    return f'''
  <section class="page bloc" data-bloc>
    {K.entete("Tes questions", "")}
    <h2 class="t3" data-m style="margin-bottom:clamp(20px,3vw,36px)">Avant de te lancer</h2>
    {K.bloc_faq({"faq": [{"q": q, "r": r} for q, r in questions]})}
  </section>'''


Q_INFORMATIQUE = ("Faut-il être à l'aise avec l'informatique ?", "Non. Il faut un téléphone, une tablette ou un ordinateur avec internet. On part de zéro, et on va au rythme de chacun.")
Q_OUTIL = ("Quel outil faut-il ?", "Un assistant gratuit suffit : ChatGPT, Claude ou Gemini. Si tu n'en as pas encore, on le choisit ensemble.")
Q_VISIO = ("Comment se passe la visio ?", "Sur Google Meet. Tu reçois un lien par email, et tu l'ouvres cinq minutes avant. Sur un ordinateur, il s'ouvre dans le navigateur. Sur un téléphone ou une tablette, l'application gratuite Google Meet peut être demandée.")


def fabrique(R, K, ecris, par_id, CFG, FL):
    T, A, typo = K.T, K.A, K.typo
    rc, r2 = "../", "../../"
    c, w, branche = D["cycle"], D["webinaire"], D["formulaires_branches"]
    px = lambda i: K.prix_texte(par_id[i]) or ""
    papiers, taches = KT.kit("papiers"), KT.kit("taches")
    pdf = f'media/ressources/{D["guide"]["fichier"]}.pdf'

    # ───────── /famille/
    parents = "".join([
        carte(K, "Gratuit", "La checklist voix clonée", "Cinq réflexes contre les faux appels d'un proche. À imprimer et à garder près du téléphone.", rc + "voix-clonee/", "Lire la checklist", "voix", FL),
        carte(K, f'{papiers["nb"]} fiches', papiers["court"], "Comprendre un courrier, contester une facture, résilier un abonnement. Tu copies, tu vérifies.", rc + papiers["page"].lstrip("/"), "Voir le kit", "kit-papiers", FL, f'{KT.prix(papiers)} €'),
        carte(K, f'{taches["nb"]} fiches', "Le kit " + taches["court"], "Les papiers, le budget, la santé, les vacances. Une fiche pour chaque situation de la vie de tous les jours.", rc + taches["page"].lstrip("/"), "Voir le kit", "kit-taches", FL, f'{KT.prix(taches)} €'),
        carte(K, "En direct", "Le cours du mercredi midi", "Une heure en visio, en petit groupe, pour débuter. On peut garder sa caméra coupée et poser ses questions dans le chat.", rc + "ia-au-quotidien/", "Choisir un mercredi", "cours", FL, px("cours-mercredi"))])
    offrir = carte(K, "À offrir", "La carte cadeau", "Une heure en visio, rien que pour eux, à réserver dans les 12 mois. Tu reçois une carte à leur nom.", rc + "cadeau/", "Voir la carte cadeau", "cadeau", FL, px("cadeau"))
    if bon():
        offrir += carte(K, "À offrir", "Le cycle « L'IA en famille »", "Quatre séances en petit groupe, à offrir à tes parents.", A(bon()), "Offrir le cycle", "bon-cycle", FL, f'{c["prix"]} €')
    loin = carte(K, "Inscriptions ouvertes" if ouvert() else "Bientôt", "Le cycle « L'IA en famille »", "Quatre séances en visio, en petit groupe : découvrir, rester proche des petits-enfants, ne pas se faire avoir, papiers, santé et voyages.", rc + "famille/cycle/", "Voir le programme", "cycle", FL, f'{c["prix"]} €' if c["prix"] else "") + \
        carte(K, "Liste des fondateurs", "Le Cercle Essentiel", "Pour ceux qui s'en servent déjà et veulent rester à jour, avec un live de questions-réponses chaque mois.", rc + "cercle/", "Découvrir le Cercle", "cercle", FL)
    if w["date"]:
        loin = carte(K, "Gratuit", "Le webinaire « L'IA en famille »", quand(K, w["date"]) + ". En visio, avec tes questions en direct.", rc + "famille/webinaire/", "S'inscrire", "webinaire", FL) + loin
    form = K.formulaire(CFG, rc, FL, "gratuit-guide", "Je reçois le guide", "C'est parti, {prenom}. Le guide est juste en dessous, et une copie arrive dans ta boîte mail.", sans="Pour recevoir le guide :", ouvre="v-guide", branche=branche)
    guide = f'''<p class="o-avant" data-m>{T("Un PDF en gros caractères, à lire à l'écran ou à imprimer : les 3 réflexes, trois situations de tous les jours et la checklist voix clonée.")}</p>
      <div class="sous-form" data-m>{form}</div>
      <div id="v-guide" data-verrou hidden><a class="btn" href="{rc}{pdf}" download data-umami-event="pdf-guide-60">Télécharger le guide (PDF) {FL}</a></div>'''
    bloc = lambda etq, titre, phrase, cartes, cls="cartes c2", ident="": f'''
  <section class="page bloc"{f' id="{ident}"' if ident else ""} data-bloc>
    {V.etiquette(etq)}
    <h2 class="t2" data-m>{V.surligne(typo(titre))}</h2>
    <p class="chapo" data-m style="margin-top:18px">{T(phrase)}</p>
    <div class="{cls} fm-t">{cartes}</div>
  </section>'''
    ecris("/famille/", "L'IA en famille : comprendre, vérifier, protéger · Isaxio Lab",
          "Pour aider tes parents avec l'IA, à leur rythme : un guide gratuit en gros caractères, la checklist voix clonée, des kits et une carte cadeau.", f'''
  <section class="page o-couv" data-bloc>
    {V.etiquette("Pour tes parents et pour toi")}
    <h1 class="titre" data-m>{V.surligne(typo("L'IA en famille : [comprendre, vérifier, protéger]"))}</h1>
    <p class="chapo" data-m>{T("Pour tes parents, à leur rythme, et pour toi qui veux les aider.")}</p>
    <div class="actions" data-m><a class="btn rouge" href="#guide" data-umami-event="famille-guide-haut">Recevoir le guide gratuit {FL}</a><a class="btn clair" href="#offrir" data-umami-event="famille-offrir-haut">Je cherche un cadeau</a></div>
  </section>''' + bloc("Pour tes parents", "Ils commencent [où ils veulent]", "Seuls, avec toi à côté, ou en direct avec moi. Il n'y a pas d'âge pour s'y mettre.", parents)
          + K.section("Gratuit", "PDF en gros caractères", V.surligne(typo("Le guide « L'IA [après 60 ans] »")), guide, "guide")
          + bloc("Pour offrir", "Une heure [rien que pour eux]", "Un cadeau qui leur sert longtemps après l'avoir ouvert.", offrir, "cartes c2", "offrir")
          + bloc("Aller plus loin", "Quand ils [y prennent goût]", "Pour continuer à plusieurs.", loin)
          + faq(K, [Q_INFORMATIQUE, Q_OUTIL, Q_VISIO,
                    ("Peut-on venir à deux ?", "Pour une heure de coaching individuel, oui, si vous êtes tous les deux devant le même écran. Pour le cours du mercredi midi, une réservation vaut pour une personne.")])
          + K.bloc_quiz(rc, FL), css=CSS)

    # ───────── /famille/cycle/
    lis = "".join(f'<li data-m><span>Séance {n}</span><div><b>{T(s["titre"])}.</b> {T(s["t"])}</div></li>' for n, s in enumerate(c["seances"], 1))
    pratique = "".join(f"<li data-m>{T(x)}</li>" for x in (
        ([("Le créneau : " + c["creneau"] + " (heure de Paris).") if c["creneau"] else "Quatre séances de " + c["duree"] + ".", "Les dates : " + liste_dates(K, c["dates"]) + "."] if c["dates"] else []) or ["Le jour et l'heure : " + (c["creneau"] or "annoncés à l'ouverture des inscriptions.")])
        + ["En visio, sur Google Meet.", "Une séance test de 20 minutes avant la première : le son, l'image, le lien. Personne ne reste bloqué le jour J.",
           (f'Un petit groupe : {c["places"]} personnes au plus.' + (f' Le cycle démarre à partir de {c["minimum"]} inscrits. Sinon, tu es remboursé en entier.' if c.get("minimum") else "")) if c["places"] else "Un petit groupe, pour que chacun puisse poser ses questions.",
           "Les replays, pour revoir une séance tranquillement."])
    if c["prix"]:
        ensuite = f'<p>{T("C" + chr(39) + "est le prix des premières sessions. Ensuite, ce sera " + str(c["prix_ensuite"]) + " €.")}</p>' if c.get("prix_ensuite") else ""
        prix = f'<div><span class="gros">{c["prix"]}{K.NBSP}€<small>TTC, par personne, les 4 séances</small></span>{ensuite}</div>'
    else:
        prix = '<span class="mot">Le prix arrive bientôt.</span>'
    if ouvert():
        payer = f'<a class="btn rouge" href="{A(c["lien_stripe"])}" data-umami-event="cycle-paiement">Je réserve ma place {FL}</a>'
    else:
        payer = '<span class="btn rouge inactif" role="note">Inscriptions pas encore ouvertes</span>'
    if bon():
        cadeau = f'<p class="o-avant" data-m>{T("Le bon cadeau est à leur nom, et ils choisissent leur session.")}</p><a class="btn clair" data-m href="{A(bon())}" data-umami-event="cycle-offrir">Offrir ce cycle {FL}</a>'
    else:
        cadeau = (f'<p class="o-avant" data-m>{T("Écris-moi leur prénom et ce qui leur ferait plaisir. Je te réponds moi-même, et on organise ça ensemble.")}</p>'
                  f'<a class="btn clair" data-m href="{A(K.ecrire(CFG, "J" + chr(39) + "offre le cycle en famille"))}" data-umami-event="cycle-offrir-email">Offrir ce cycle, par email {FL}</a>'
                  f'<p class="note" data-m style="margin-top:18px">{T("Tu préfères une heure en tête-à-tête ?")} <a href="{r2}cadeau/" data-umami-event="cycle-cadeau">{T("La carte cadeau" + (" · " + px("cadeau") if px("cadeau") else ""))}</a></p>')
    prevenir = K.formulaire(CFG, r2, FL, "famille-cycle", "Préviens-moi de l'ouverture", "C'est noté, {prenom}. Je t'écris dès que les inscriptions ouvrent.", sans="Écris-moi en privé pour être prévenu.", classe_btn="btn", branche=branche)
    ecris("/famille/cycle/", "Le cycle « L'IA en famille » · 4 séances en visio · Isaxio Lab",
          "Quatre séances en visio, en petit groupe, pour découvrir l'IA sans peur, rester proche des petits-enfants et ne pas se faire avoir.", f'''
  <section class="page o-couv" data-bloc>
    <p class="o-fil" data-m><a href="{rc}">L'IA en famille</a> · Le cycle</p>
    <h1 class="titre" data-m>{V.surligne(typo("Quatre séances pour apprivoiser l'IA, [ensemble]"))}</h1>
    <p class="chapo" data-m>{T("En visio, en petit groupe, à leur rythme. Pour tes parents, tes grands-parents, et pour toi si tu veux les accompagner.")}</p>
    {f'<p class="phrase" data-m style="margin-top:22px">{T(liste_dates(K, c["dates"]).capitalize() + ", " + (c["creneau"].split(" ", 2)[-1] if c["creneau"] else ""))}</p>' if c["dates"] else ""}
    <div class="actions" data-m><a class="btn rouge" href="#ouverture" data-umami-event="cycle-haut">{T("Je réserve" if ouvert() else "Préviens-moi de l'ouverture")} {FL}</a></div>
  </section>''' + K.section("Le programme", "4 séances", T("Une séance, un sujet"), f'<ol class="o-pas">{lis}</ol>')
          + sante(V.methode(typo)) + K.section("En pratique", "", T("Comment ça se passe"), f'<ul class="recois-l">{pratique}</ul>')
          + K.section("Réserver", "", T("Ta place" if ouvert() else "Sois prévenu en premier"),
                      f'<div class="boite o-prix" data-m>{prix}{payer}</div>' + ("" if ouvert() else f'<div class="sous-form" data-m>{prevenir}</div>'), "ouverture")
          + K.section("Offrir", "", T("Tu veux leur offrir ?"), cadeau, "offrir")
          + faq(K, [Q_INFORMATIQUE, Q_OUTIL, Q_VISIO]), css=CSS)

    # ───────── /famille/webinaire/
    date = quand(K, w["date"]) if w["date"] else ""
    bouton = "Je m'inscris" if date else "Préviens-moi de la date"
    form = K.formulaire(CFG, r2, FL, "famille-webinaire", bouton, "C'est noté, {prenom}. " + ("Je t'envoie le lien Google Meet par email avant le webinaire." if date else "Je t'écris dès que la date est fixée."), sans="Écris-moi en privé pour t'inscrire.", branche=branche)
    ecris("/famille/webinaire/", "Le webinaire gratuit « L'IA en famille » · Isaxio Lab",
          "Un rendez-vous gratuit en visio, chaque mois, pour aider tes parents à comprendre l'IA et à ne pas se faire avoir.", f'''
  <section class="page o-couv" data-bloc>
    <p class="o-fil" data-m><a href="{rc}">L'IA en famille</a> · Le webinaire</p>
    <h1 class="titre" data-m>{V.surligne(typo("Une fois par mois, on en parle [en famille]"))}</h1>
    <p class="chapo" data-m>{T("Un rendez-vous gratuit, en visio. Je montre, vous posez vos questions, et tout le monde repart avec un réflexe à garder.")}</p>
    <p class="phrase" data-m style="margin-top:22px">{T(date or "La date arrive bientôt.")}</p>
    <div class="actions" data-m><a class="btn rouge" href="#inscription" data-umami-event="webinaire-haut">{T(bouton)} {FL}</a></div>
  </section>''' + K.section("Pour qui", "", T("Viens avec tes parents, ou viens pour eux"), K.liste([
              "Tes parents ou tes grands-parents entendent parler de l'IA partout, et n'osent pas demander.",
              "Tu veux les prévenir contre les faux appels, sans leur faire peur.",
              "Vous voulez poser une question à quelqu'un, en direct."]))
          + K.section("Gratuit", "Prénom et email", T("Garde ta place" if date else "Sois prévenu en premier"), form, "inscription")
          + faq(K, [("C'est vraiment gratuit ?", "Oui. À la fin, je te dis en deux mots comment continuer si tu en as envie. Rien d'obligatoire."), Q_INFORMATIQUE, Q_VISIO,
                    ("Peut-on venir à deux ?", "Oui. Une seule inscription suffit si vous êtes devant le même écran.")]), css=CSS)

    # ───────── /kits/proteger-tes-parents/ (« Bientôt » : ni prix, ni achat)
    kit = next(k for k in KT.D["a_venir"] if k["id"] == "parents")
    vote = K.formulaire(CFG, r2, FL, "kits", "Je vote pour ce kit", "Merci {prenom}. Ton vote est compté, et tu seras prévenu à la sortie.", sans="Écris-moi en privé.", caches=("kit",)).replace('name="kit" value=""', 'name="kit" value="parents"')
    som = "".join(f"<li data-m>{T(x)}</li>" for x in D["kit"]["situations"])
    ecris(kit["page"], "Protéger tes parents · le kit en préparation · Isaxio Lab",
          "Un kit en préparation pour aider tes parents : voix clonée, faux SMS, dictée vocale, courriers. Vote pour lui et sois prévenu à la sortie.", f'''
  <section class="page o-couv" data-bloc data-kit-vue="parents">
    <p class="o-fil" data-m><a href="{rc}">Les kits</a> · {T(kit["nom"])}</p>
    {V.etiquette("Bientôt")}
    <h1 class="titre" data-m>{V.surligne(typo("Protéger tes parents, [sans leur faire peur]"))}</h1>
    <p class="chapo" data-m>{T("Des fiches à faire avec eux, pour déjouer les arnaques et profiter de l'IA sans se faire piéger.")}</p>
    {f'<p class="phrase" data-m style="margin-top:22px">{T(str(D["kit"]["prix"]) + " € TTC à sa sortie. Rien à payer aujourd" + chr(39) + "hui.")}</p>' if D["kit"].get("prix") else ""}
    <div class="actions" data-m><a class="btn rouge" href="#vote" data-umami-event="kit-parents-vote-haut">Je vote pour ce kit {FL}</a><a class="btn clair" href="{r2}voix-clonee/" data-umami-event="kit-parents-voix">{T("La checklist voix clonée (gratuit)")}</a></div>
  </section>''' + K.section("Ce qu'on prépare", "Le contenu peut encore bouger", T("Les situations prévues"), f'<ol class="sommaire-k">{som}</ol>') + f'''
  <section class="page bloc" data-bloc>
    {K.entete("Pour qui", "")}
    {K.bloc_qui(dict(pour_qui=["Tes parents reçoivent des appels ou des SMS bizarres.", "Tu veux leur montrer l'IA, sans faire à leur place."], pas_pour_qui=["L'arnaque a déjà eu lieu. Appelle leur banque tout de suite, puis va sur 17Cyber (cybermalveillance.gouv.fr)."]))}
  </section>''' + K.section("Ton vote compte", "Aucun paiement aujourd'hui", T("Sois prévenu à la sortie"), vote, "vote") + f'''
  <section class="page bloc" data-bloc><div class="encart-k" data-m><p>{T("En attendant, tout ce qui existe déjà pour eux")}<small>{T("Le guide gratuit, la carte cadeau et le cours du mercredi midi.")}</small></p><a class="btn clair" href="{r2}famille/" data-umami-event="kit-parents-famille">{T("L'IA en famille")} {FL}</a></div></section>''', css=CSS)
