#!/usr/bin/env python3
"""Pages du catalogue de lab.isaxio.com, fabriquées à partir de _content/offres.json.
Appelé par construire.py. Aucun prix interne ne sort d'ici tant que afficher_prix vaut false."""
import json, sys, os, re, html as H
import vente as V

DATES = []
TEMOINS = []

SITE = "https://lab.isaxio.com"
NBSP = " "
MENTION = "Zéro spam. Ton email sert seulement à t'envoyer ce que tu as demandé. Désinscription en un clic. Détails dans les "
CASE = "J'accepte de recevoir ce que j'ai demandé, puis quelques emails d'Isaxio Lab (désinscription en un clic)"
MERCI = "C'est noté, {prenom}. Regarde ta boîte mail (et les indésirables, au cas où)."
COULOIR = {"toi": "Pour toi", "entreprise": "Pour ton entreprise", "commun": "Gratuit"}
NOUS = [
    "On s'appelle Renaud et Karim. Avant Isaxio, on a mené de grands projets digitaux pendant quinze ans, chez Accenture, Groupe M6, Canal+ et BPCE.",
    "Aujourd'hui, l'IA fait partie de notre travail de tous les jours. Renaud explique l'IA en vidéo sur Instagram et anime le cours du mercredi midi. Karim accompagne surtout les dirigeants et leurs équipes.",
]


OUVERTE = False   # BOUTIQUE_OUVERTE de config.json : les liens vers /boutique/ n'existent qu'à l'ouverture


def charge(R):
    global TEMOINS, OUVERTE
    def lis(nom):
        return json.load(open(f"{R}/_content/{nom}.json", encoding="utf-8"))
    offres = lis("offres")["offres"]
    TEMOINS = lis("temoignages")["temoignages"]
    chemin = f"{R}/_content/prix-internes.json"
    prix = json.load(open(chemin, encoding="utf-8")) if os.path.exists(chemin) else {}
    cfg = lis("config")
    OUVERTE = bool(cfg.get("BOUTIQUE_OUVERTE"))
    return offres, cfg, lis("quiz"), prix


def typo(s):
    """Espaces insécables à la française."""
    s = re.sub(r" ([?!:»])", NBSP + r"\1", s)
    s = s.replace("« ", "«" + NBSP)
    s = re.sub(r"(\d) (h|min|€|mois|jours|minutes|heures|ans)\b", r"\1" + NBSP + r"\2", s)
    s = re.sub(r"\bh (\d)", "h" + NBSP + r"\1", s)
    return s


def T(s):
    return H.escape(typo(s), quote=False)


def A(s):
    return H.escape(s, quote=True)


def lien(racine, page):
    if page.startswith("http"):
        return page
    p = page.lstrip("/")
    return (racine + p) if (racine + p) else "./"


def prix_public(o, PRIX):
    """(montant, unité) seulement si Renaud a décidé de l'afficher (afficher_prix). Depuis le 21/12, le prix s'affiche même sans lien de paiement."""
    if not o.get("afficher_prix"):
        return None
    if o.get("prix_interne") is not None:
        return o["prix_interne"], o.get("prix_unite", "")
    p = PRIX.get(o["id"], {})
    if p.get("prix") is None:
        return None
    return p["prix"], p.get("unite", "")


def menu(racine):
    return [(racine + "#formules", "Les formules"), (racine + "gratuit/", "Gratuit")] + ([(racine + "boutique/", "Boutique")] if OUVERTE else []) + [(racine + "manifeste/", "Le manifeste"),
            (racine + "#nous", "Qui nous sommes"), (racine + "#contact", "Nous écrire"), ("https://axio-assistant.com/", "Axio ↗")]


# ───────────────────────── composants

def carte_offre(o, racine, FL, PRIX, CFG, quiz=False):
    """Carte d'une offre (accueil et résultat du quiz) : badge, pastille de prix, promesse, trois puces, ce que tu reçois, bouton."""
    p = prix_public(o, PRIX)
    cible = lien(racine, o["page"])
    pts = "".join(f"<li>{T(x)}</li>" for x in o.get("points_carte", [])[:3])
    paiement = o.get("cta_paiement", {}).get("url")
    if p:
        pastille = f'<span class="prix-p">{p[0]}{NBSP}€<span class="vh"> {T(p[1])}</span></span>'
    elif o.get("offert"):
        pastille = ""
    else:
        pastille = f'<span class="prix-p mot">{T("On en parle d" + chr(39) + "abord")}</span>'
    if p and paiement:
        label, cible_btn = o["cta_paiement"]["label"], lien(racine, paiement)
    else:
        label, cible_btn = o.get("carte_bouton", o["cta"]["label"]), cible
    avant = " avant" if o.get("en_avant") and not quiz else ""
    acc = '<p class="mot acc" hidden></p>' if quiz else ""
    recois = f'<p class="recois"><b>Ce que tu reçois</b>{T(o["recois_carte"])}</p>' if o.get("recois_carte") else ""
    dates = V.pastilles_dates(racine, DATES) if o["id"] == "cours-mercredi" and DATES and not quiz else ""
    return f'''<article class="boite carte{avant}">
          <div class="haut-c"><span class="badge">{T(o.get("badge") or o.get("rubrique", ""))}</span>{pastille}</div>
          <h3>{T(o["nom_carte"])}</h3>{acc}
          <p class="pro">{T(o["promesse"])}</p>
          <ul>{pts}</ul>
          {recois}
          <p class="fmt">{T(o["format"])}</p>
          <div class="bas"><a class="btn rouge" href="{A(cible_btn)}" data-umami-event="{"quiz" if quiz else "accueil"}-{o["id"]}">{T(label)} {FL}</a></div>{dates}
        </article>'''


def carte_ressource(o, racine, FL, evt="accueil"):
    return f'''<a class="boite carte" href="{A(lien(racine, o["page"]))}" data-umami-event="{evt}-{o["id"]}" data-m>
          <p class="rub">{T(o["format"])}</p>
          <h3>{T(o["nom_carte"])}</h3>
          <p class="pro">{T(o["promesse"])}</p>
          <span class="va">{T(o["cta"]["label"])} {FL}</span>
        </a>'''


def ecrire(CFG, sujet=""):
    """Lien « Écris-moi en privé » : un email à Renaud, avec un objet qui dit d'où vient la personne."""
    from urllib.parse import quote
    sujet = {"gratuit-donnees": "La checklist données", "gratuit-jouet": "La checklist jouet", "gratuit-voix": "La checklist voix clonée",
             "kits": "Les kits", "quiz": "Le quiz", "regles": "Les 10 règles", "manifeste": "Le manifeste"}.get(sujet, sujet)
    return f'mailto:{CFG["EMAIL"]}' + (f'?subject={quote("Isaxio Lab · " + sujet)}' if sujet else "")


def formulaire(CFG, racine, FL, source, bouton, merci=MERCI, sans="", discret=False, caches=(), choix=None):
    """Le formulaire commun. Sans adresse d'envoi (FORM_ENDPOINT vide), il laisse la place au message privé (email)."""
    ecr = A(ecrire(CFG, source))
    if not CFG.get("FORM_ENDPOINT"):
        if discret:
            return f'<p class="fx-sans">{T(sans)} <a href="{ecr}" data-umami-event="{source}-email">Écris-moi en privé</a>.</p>'
        intro = f"<p>{T(sans)}</p>" if sans else ""
        return f'<div class="fx-sans">{intro}<a class="btn rouge" href="{ecr}" data-umami-event="{source}-email">Écris-moi en privé {FL}</a></div>'
    i = "f-" + source
    champs_caches = f'<input type="hidden" name="source" value="{A(source)}">' + "".join(f'<input type="hidden" name="{c}" value="">' for c in caches)
    bloc_choix = ""
    if choix:
        radios = "".join(f'<label><input type="radio" name="{choix["nom"]}" value="{A(v)}" required> {T(t)}</label>' for v, t in choix["options"])
        bloc_choix = f'<fieldset><legend>{T(choix["legende"])}</legend>{radios}</fieldset>'
    return f'''<form class="fx" id="{i}" method="post" action="{A(CFG["FORM_ENDPOINT"])}" data-merci="{A(typo(MERCI))}">
        {champs_caches}
        <p class="piege" aria-hidden="true"><label>Laisse ce champ vide <input type="text" name="site_web" tabindex="-1" autocomplete="off"></label></p>
        {bloc_choix}
        <label for="{i}-p">Prénom <input type="text" id="{i}-p" name="prenom" autocomplete="given-name" required></label>
        <label for="{i}-e">Email <input type="email" id="{i}-e" name="email" autocomplete="email" required></label>
        <label class="coche" for="{i}-n"><input type="checkbox" id="{i}-n" name="consentement" value="oui" required> <span>{T(CASE)}</span></label>
        <button class="btn rouge" type="submit">{T(bouton)} {FL}</button>
        <p class="erreur" role="alert" hidden>Oups, ça n'est pas passé. <a href="{ecr}">Écris-moi en privé</a>.</p>
        <p class="note">{T(MENTION)}<a href="{racine}ia-au-quotidien/mentions-legales/">mentions légales</a>.</p>
      </form>
      <p class="fx-merci" role="status" tabindex="-1" hidden></p>'''


def entete(rub, droite=""):
    d = f"<span>{T(droite)}</span>" if droite else ""
    return f'<div class="entete" data-m><p class="rub">{T(rub)}</p>{d}</div>'


def benefices(liste):
    return '<div class="o-benef">' + "".join(
        f'<div data-m><span class="gros">{n}</span><b>{T(b)}</b></div>' for n, b in enumerate(liste, 1)) + "</div>"


def deroule(o, num=False):
    lis = "".join(f'<li data-m><span>{T(e["duree"])}</span><div>{T(e["t"])}</div></li>' for e in o["deroule"])
    return f'<ol class="o-pas{" num" if num else ""}">{lis}</ol>'


def liste(items):
    return '<ul class="o-liste">' + "".join(f"<li data-m>{T(x)}</li>" for x in items) + "</ul>"


def bloc_regles(nums, racine, RULE, picto):
    return '<div class="o-regles">' + "".join(
        f'<a class="o-regle" href="{racine}manifeste/#regle-{n}" data-m><span class="gros">{n:02d}</span><span><small>Règle {n} du manifeste</small><b>{T(RULE[n])}</b></span>{picto(n)}</a>'
        for n in nums) + "</div>"


def bloc_qui(o):
    oui, non = o.get("pour_qui", []), o.get("pas_pour_qui", [])
    b = f'<div class="boite" data-m><h3>Pour toi si</h3>{liste(oui)}</div>'
    if non:
        b += f'<div class="boite non" data-m><h3>Pas pour toi si</h3>{liste(non)}</div>'
    return f'<div class="o-qui{"" if non else " seul"}">{b}</div>'


def bloc_faq(o):
    return '<div class="faq">' + "".join(
        f'<details data-m><summary>{T(q["q"])}</summary><p>{T(q["r"])}</p></details>' for q in o["faq"]) + "</div>"


def bouton(o, racine, FL, PRIX, CFG, classe="btn rouge"):
    """Le bouton d'une offre : paiement si le lien Stripe existe, réservation si l'adresse existe, sinon message privé (email)."""
    if prix_public(o, PRIX) and o.get("cta_paiement", {}).get("url"):
        c = o["cta_paiement"]
        return f'<a class="{classe}" href="{A(lien(racine, c["url"]))}" data-umami-event="{o["id"]}-paiement">{T(c["label"])} {FL}</a>'
    r = o.get("cta_reservation")
    if r and CFG.get(r["config"]):
        return f'<a class="{classe}" href="{A(CFG[r["config"]])}" target="_blank" rel="noopener" data-umami-event="{o["id"]}-reservation">{T(r["label"])} {FL}</a>'
    c = o["cta"]
    if c["url"].startswith("mailto:"):
        return f'<a class="{classe}" href="{A(ecrire(CFG, o.get("nom_carte") or o["nom"]))}" data-umami-event="{o["id"]}-ecris">{T(c["label"])} {FL}</a>'
    return f'<a class="{classe}" href="{A(c["url"])}" target="_blank" rel="noopener" data-umami-event="{o["id"]}-ecris">{T(c["label"])} {FL}</a>'


def bloc_prix(o, racine, FL, PRIX, CFG):
    p = prix_public(o, PRIX)
    if p:
        gauche = f'<span class="gros">{p[0]}{NBSP}€<small>{T(p[1])}</small></span>'
    elif o.get("offert"):
        gauche = '<span class="mot">Offert, sans engagement.</span>'
    else:
        gauche = f'<span class="mot">{T("On en parle d" + chr(39) + "abord.")}</span>'
    return f'<div class="boite o-prix" data-m>{gauche}{bouton(o, racine, FL, PRIX, CFG)}</div>'


def bloc_quiz(racine, FL):
    return f'''
  <section class="page bloc" data-bloc>
    <div class="o-quiz"><div>
      <p class="phrase" data-m>Pas encore sûr{NBSP}? <i>Fais le quiz.</i></p>
      <a class="btn clair" data-m href="{racine}quiz/" data-umami-event="bas-quiz">Faire le quiz (2{NBSP}min) {FL}</a>
    </div></div>
  </section>'''


def section(rub, droite, titre, corps, ident=""):
    i = f' id="{ident}"' if ident else ""
    return f'''
  <section class="page bloc"{i} data-bloc>
    {entete(rub, droite)}
    <div class="o-2col">
      <div><h2 class="t3" data-m>{titre}</h2></div>
      <div>{corps}</div>
    </div>
  </section>'''


def couverture(o, racine, FL, PRIX, CFG, fil=None, h="h1", second=None):
    """Haut d'une page d'offre : étiquette, titre surligné, sous-titre, deux boutons, ligne de preuve, trois bénéfices, puis les bulles."""
    et = o.get("etiquette") or fil or f'{o.get("couloir_libelle") or COULOIR[o["couloir"]]} · {o["format"]}'
    if second is None:
        second = f'<a class="btn clair" href="{racine}quiz/" data-umami-event="{o["id"]}-quiz">Je fais le diagnostic (2{NBSP}min)</a>'
    return f'''
  <section class="page o-couv" data-bloc>
    {V.etiquette(typo(et))}
    <{h} class="titre" data-m>{V.surligne(typo(o.get("titre_surligne") or o["nom"]))}</{h}>
    <p class="chapo" data-m>{T(o["sous_titre"])}</p>
    <div class="actions" data-m>{bouton(o, racine, FL, PRIX, CFG)}{second}</div>
    <p class="preuve o-preuve" data-m>{T(V.PREUVE)}</p>
    {benefices(o["benefices"])}
  </section>''' + bloc_bulles(o)


def bloc_bulles(o, apres=""):
    if not o.get("bulles"):
        return ""
    av, ap = o["bulles"]
    return f'''
  <section class="page bloc" data-bloc>
    {V.etiquette("Ce qui change")}
    <div class="o-2col">
      <div><h2 class="t3" data-m>Ce que ça <mark class="sl">change</mark></h2></div>
      <div>{V.bulles(typo(av), typo(ap))}</div>
    </div>{apres}
  </section>'''


def corps_offre(o, racine, FL, PRIX, CFG, RULE, picto, num=False, apres_recois="", avant_faq="", suite=""):
    """La trame commune d'une page d'offre, sans la couverture : déroulé, ce que tu reçois, pour qui, règles, témoignages, questions, clôture sombre."""
    s = ""
    avant = f'<p class="o-avant" data-m>{T(o["avant"])}</p>' if o.get("avant") else ""
    s += section(o.get("deroule_rub", "Comment ça se passe"), o["format"], T(o["deroule_titre"]), avant + deroule(o, num))
    if o.get("recois"):
        opt = f'<p class="o-avant" data-m style="margin:18px 0 0">{T(o["option"])}</p>' if o.get("option") else ""
        lis = "".join(f"<li data-m>{T(x)}</li>" for x in o["recois"])
        milieu = f'<div class="milieu" data-m>{bouton(o, racine, FL, PRIX, CFG)}</div>'
        s += section("En pratique", "", o.get("recois_titre", "Ce que tu reçois"), f'<ul class="recois-l">{lis}</ul>' + opt + apres_recois + milieu)
    s += f'''
  <section class="page bloc" data-bloc>
    {entete("Pour qui", "")}
    {bloc_qui(o)}
  </section>'''
    if o.get("regles"):
        n = len(o["regles"])
        s += section("Le manifeste", f"{n} règle{'s' if n > 1 else ''}", "La règle du manifeste" if n == 1 else "Les règles du manifeste",
                     bloc_regles(o["regles"], racine, RULE, picto))
    s += V.temoignages(TEMOINS, o["id"])
    s += avant_faq
    if o.get("faq"):
        s += f'''
  <section class="page bloc" data-bloc>
    {entete("Tes questions", "")}
    <h2 class="t3" data-m style="margin-bottom:clamp(20px,3vw,36px)">Avant de te lancer</h2>
    {bloc_faq(o)}
  </section>'''
    p = prix_public(o, PRIX)
    s += V.cloture("Prêt à [commencer] ?", T(o["promesse"]), "", ident="reserver",
                   plus=bloc_prix(o, racine, FL, PRIX, CFG) + suite)
    texte = T(o["nom_carte"]) + (f" · {p[0]}{NBSP}€" if p else "")
    s += V.barre_mobile(texte, "#reserver", "Réserver" if p else "On en parle", f'{o["id"]}-barre')
    return s + bloc_quiz(racine, FL)


def fiche_checklist(o, racine, FL, CFG, RULE):
    c = o["checklist"]
    n = o["regles"][0]
    intro = f'<p class="intro" data-m>{T(c["intro"])}</p>' if c["intro"] else ""
    pts = "".join(f'<li data-m><span class="gros">{k}</span><div><b>{T(p["t"])}</b><p>{T(p["d"])}</p></div></li>' for k, p in enumerate(c["points"], 1))
    apres = f'<p class="apres" data-m>{T(c["apres"])}</p>' if c["apres"] else ""
    pdf = f'{racine}media/ressources/{o["fichier"]}.pdf'
    form = formulaire(CFG, racine, FL, "gratuit-" + o["ancre"], "Recevoir les prochaines ressources",
                      "Merci {prenom}. Tu recevras les prochaines ressources.", sans="Pour recevoir les prochaines ressources :", discret=True)
    return f'''
    <article class="boite fiche-c" id="{o["ancre"]}" data-bloc>
      <p class="rub" data-m>Checklist · règle {n}</p>
      <h2 data-m>{T(c["titre"])}</h2>
      {intro}
      <ol>{pts}</ol>
      {apres}
      <p class="pied-c" data-m><a href="{racine}manifeste/#regle-{n}">Règle n°{n} du manifeste Isaxio Lab</a> · {T(RULE[n])}</p>
      <div class="actions" data-m><a class="btn rouge" href="{pdf}" download data-umami-event="pdf-{o["fichier"]}">Télécharger le PDF {FL}</a></div>
      <div class="sous-form" data-m><h3>Reçois les prochaines ressources</h3>{form}</div>
    </article>'''


def bloc_lien(o, racine, FL, rub):
    return f'''
    <article class="boite fiche-c" id="{o["id"]}" data-bloc>
      <p class="rub" data-m>{T(rub)}</p>
      <h2 data-m>{T(o["nom"])}</h2>
      <p class="intro" data-m>{T(o["promesse"])}</p>
      <div class="actions" data-m><a class="btn rouge" href="{A(lien(racine, o["page"]))}" data-umami-event="gratuit-{o["id"]}">{T(o["cta"]["label"])} {FL}</a></div>
    </article>'''


# ───────────────────────── accueil : formules et ressources gratuites

def accueil_formules(offres, FL, PRIX, CFG):
    def volet(couloir):
        liste_o = [o for o in offres if o["type"] == "offre" and o["statut"] == "live" and o["couloir"] == couloir]
        liste_o.sort(key=lambda o: 0 if o.get("en_avant") else 1)
        return "".join(carte_offre(o, "", FL, PRIX, CFG) for o in liste_o)
    return f'''
  <section class="page bloc" id="formules" data-bloc>
    {V.etiquette("Les formules")}
    <h2 class="t2" data-m>Choisis <mark class="sl">ta porte d'entrée</mark></h2>
    <p class="chapo" data-m style="margin-top:18px">On part de ce qui te pèse dans ta semaine, et on travaille sur tes vrais dossiers. Les outils viennent après.</p>
    <input type="radio" name="couloir" id="c1" checked><input type="radio" name="couloir" id="c2">
    <div class="onglets" role="group" aria-label="Choisis ton couloir" data-m>
      <label for="c1">Pour toi</label>
      <label for="c2">Pour ton entreprise</label>
    </div>
    <div class="cartes volet v1">{volet("toi")}</div>
    <div class="cartes volet v2">{volet("entreprise")}</div>
  </section>
'''


def ligne_boutique(racine, evt, texte, page):
    """Lien vers la boutique, seulement quand elle est ouverte (« CGV validées, boutique ouverte »)."""
    if not OUVERTE:
        return ""
    return f'<p class="note" data-m style="margin-top:18px"><a href="{racine}{page}" data-umami-event="{evt}">{T(texte)}</a></p>'


def accueil_gratuit(offres, FL):
    par_id = {o["id"]: o for o in offres}
    cartes = "".join(carte_ressource(par_id[i], "", FL) for i in ("quiz", "regles", "checklist-voix", "kits") if par_id[i]["statut"] in ("live", "waitlist"))
    return f'''
  <section class="page bloc" id="gratuit" data-bloc>
    {V.etiquette("Gratuit · sans email obligatoire")}
    <h2 class="t2" data-m>Avant de payer <mark class="sl">quoi que ce soit</mark></h2>
    <p class="chapo" data-m style="margin-top:18px">Commence par là. Si ça te parle, on se retrouve un mercredi.</p>
    <div class="cartes c4" style="margin-top:clamp(22px,3vw,36px)">{cartes}</div>
    <div class="actions" data-m><a class="btn clair" href="gratuit/" data-umami-event="accueil-gratuit">Toutes les ressources {FL}</a></div>{ligne_boutique("", "accueil-boutique", "Tu préfères avancer seul ? La boutique : un guide pour les pros, un kit pour protéger tes parents.", "boutique/")}
  </section>
'''


# ───────────────────────── fabrication des pages

def fabrique(R, o_):
    haut, tete, pied, picto, FL, RULE, PREFS = (o_[k] for k in ("haut", "tete", "pied", "picto", "FL", "RULE", "PREFS"))
    offres, CFG, QUIZ, PRIX = charge(R)
    par_id = {o["id"]: o for o in offres}
    rc = "../"
    CSS = f'<link rel="stylesheet" href="{rc}catalogue.css">\n'
    pages = {}

    def ecris(chemin, titre, desc, corps, css="", scripts=""):
        url = SITE + chemin
        doc = haut(rc, titre, desc, url, css, CSS) + tete(rc, menu(rc), rc) + "\n<main>" + corps + "\n</main>\n" + pied(rc) + \
            f'<script src="{rc}lab.js"></script>\n<script src="{rc}catalogue.js"></script>\n{scripts}</body>\n</html>\n'
        os.makedirs(R + chemin, exist_ok=True)
        open(R + chemin + "index.html", "w", encoding="utf-8").write(doc)
        pages[chemin] = doc

    kw = dict(racine=rc, FL=FL, PRIX=PRIX, CFG=CFG)

    # /seance/
    o = par_id["seance"]
    ecris("/seance/", "Une heure rien que pour toi · la séance individuelle d'Isaxio Lab", o["promesse"],
          couverture(o, **kw) + corps_offre(o, RULE=RULE, picto=picto, **kw,
            suite=f'<div class="o-suite" data-m><a class="btn clair" href="{rc}ia-au-quotidien/">Tu préfères un cours en groupe{NBSP}? Le mercredi midi {FL}</a></div>'))

    # /cadeau/
    o = par_id["cadeau"]
    lr = o["lien_ressource"]
    voix = f'<p class="o-avant" data-m style="margin:22px 0 14px">{T(lr["texte"])}</p><a class="btn clair" data-m href="{A(lien(rc, lr["url"]))}" data-umami-event="cadeau-voix">{T(lr["label"])} {FL}</a>' + \
        ligne_boutique(rc, "cadeau-kit", "Tu préfères leur laisser un guide ? Le kit « Protéger tes parents », 15 € en prévente.", "boutique/kit-parents/")
    ecris("/cadeau/", "Offre l'IA à tes parents · la carte cadeau d'Isaxio Lab", o["promesse"],
          couverture(o, **kw) + corps_offre(o, RULE=RULE, picto=picto, num=True, apres_recois=voix, **kw))

    # /equipes/
    o = par_id["atelier-equipe"]
    ecris("/equipes/", "L'atelier d'équipe · Isaxio Lab", o["promesse"],
          couverture(o, **kw, second=f'<a class="btn clair" href="{rc}dirigeants/#scan" data-umami-event="equipes-scan-haut">Commencer par le scan offert</a>') + corps_offre(o, RULE=RULE, picto=picto, **kw,
            suite=f'<div class="o-suite" data-m><a class="btn clair" href="{rc}dirigeants/#scan" data-umami-event="equipes-scan">Commencer par le scan offert (15{NBSP}min) {FL}</a><a class="btn clair" href="{rc}dirigeants/">Voir le parcours dirigeant {FL}</a></div>'))

    # /dirigeants/ : le scan en haut, puis le parcours
    s, o = par_id["scan"], par_id["parcours-dirigeant"]
    nous = "".join(f"<p>{T(p)}</p>" for p in NOUS)
    qui_on_est = f'''
  <section class="page bloc" data-bloc>
    {entete("Qui on est", "Karim et Renaud")}
    <div class="o-2col">
      <div><h2 class="t3" data-m>Karim et Renaud<em>Deux coachs de terrain.</em></h2></div>
      <div class="boite nous-o" data-m>{nous}</div>
    </div>
  </section>'''
    corps = f'''
  <section class="page o-couv" id="scan" data-bloc>
    {V.etiquette(typo(s["etiquette"]))}
    <h1 class="titre" data-m>{V.surligne(typo(s["titre_surligne"]))}</h1>
    <p class="chapo" data-m>{T(s["sous_titre"])}</p>
    <div class="actions" data-m>{bouton(s, **kw)}<a class="btn clair" href="#parcours">Voir le parcours dirigeant {FL}</a></div>
    <p class="preuve o-preuve" data-m>{T(V.PREUVE)}</p>
    {benefices(s["benefices"])}
  </section>''' + bloc_bulles(s) + f'''
  <section class="page bloc" id="calcul" data-bloc>
    {V.etiquette("Calcule")}
    <h2 class="t2" data-m>Ce que la paperasse <mark class="sl">te coûte</mark></h2>
    {V.simulateur_paperasse(bouton(s, **kw))}
  </section>''' + section("Le scan", s["format"], T(s["deroule_titre"]), deroule(s) + '<div style="margin-top:22px">' + bloc_regles(s["regles"], rc, RULE, picto) + "</div>") + f'''
  <section class="page bloc" id="parcours" data-bloc>
    {entete("Le parcours dirigeant", o["format"])}
    <h2 class="titre" data-m style="font-size:clamp(40px,7.4vw,108px)">{T(o["nom"])}</h2>
    <p class="chapo" data-m style="margin-top:clamp(18px,2.4vw,30px);font-size:clamp(20px,2vw,26px)">{T(o["sous_titre"])}</p>
    {benefices(o["benefices"])}
  </section>''' + corps_offre(o, RULE=RULE, picto=picto, **kw, avant_faq=qui_on_est,
        suite=f'<div class="o-suite" data-m><a class="btn clair" href="{rc}equipes/" data-umami-event="dirigeants-equipes">Pour ton équipe{NBSP}: l\'atelier {FL}</a><a class="btn clair" href="https://axio-assistant.com/" data-umami-event="dirigeants-axio">Et quand tu veux passer à l\'action{NBSP}: Axio {FL}</a></div>')
    ecris("/dirigeants/", "Dirigeants · le scan IA offert et le parcours dirigeant d'Isaxio Lab", s["promesse"], corps)

    # /cohorte/ et /soiree/ : construites, non liées
    for ident, titre in (("cohorte", "Apprivoiser l'IA en 4 semaines · Isaxio Lab"), ("soiree", "La soirée « L'IA sans peur » · Isaxio Lab")):
        o = par_id[ident]
        ecris(o["page"], titre, o["promesse"], couverture(o, **kw) + corps_offre(o, RULE=RULE, picto=picto, num=(ident == "soiree"), **kw))

    # /gratuit/
    blocs = bloc_lien(par_id["quiz"], rc, FL, "Quiz · 2 minutes")
    blocs += bloc_lien(par_id["regles"], rc, FL, "Le manifeste · une page")
    for i in ("checklist-donnees", "checklist-voix", "checklist-jouet"):
        blocs += fiche_checklist(par_id[i], rc, FL, CFG, RULE)
        if i == "checklist-voix" and OUVERTE:
            blocs += f'<div data-bloc>{ligne_boutique(rc, "gratuit-kit", "Pour aller plus loin avec tes parents : le kit « Protéger tes parents », 10 situations, 15 € en prévente.", "boutique/kit-parents/")}</div>'
    blocs += bloc_lien(par_id["kits"], rc, FL, "Les kits · bientôt")
    ch = par_id["charte-modele"]
    if ch["statut"] == "live":
        lignes = "".join(f"<li data-m><span class=\"gros\">{k}</span><div><b>{T(x)}</b></div></li>" for k, x in enumerate(ch["modele"], 1))
        blocs += f'''
    <article class="boite fiche-c" id="charte" data-bloc>
      <p class="rub" data-m>Pour ton équipe · une page à remplir</p>
      <h2 data-m>{T(ch["nom"])}</h2>
      <p class="intro" data-m>{T(ch["promesse"])}</p>
      <ol>{lignes}</ol>
      <div class="sous-form" data-m><h3>Reçois le modèle par email</h3>{formulaire(CFG, rc, FL, "gratuit-charte", "Recevoir le modèle", "Merci {prenom}. Le modèle arrive dans ta boîte.", sans="Pour recevoir le modèle :")}</div>
    </article>'''
    ecris("/gratuit/", "Gratuit · des ressources courtes pour commencer avec l'IA · Isaxio Lab",
          "Un quiz, les dix règles et trois checklists à imprimer. Gratuit, sans email obligatoire.", f'''
  <section class="page o-couv" data-bloc>
    <p class="o-fil" data-m>Gratuit · sans email obligatoire</p>
    <h1 class="titre" data-m>Pour commencer, sans rien payer</h1>
    <p class="chapo" data-m>Des ressources courtes, utiles tout de suite. Prends ce qui te sert.</p>
  </section>
  <section class="page bloc"><div class="pile">{blocs}
  </div></section>''' + bloc_quiz(rc, FL))

    # /regles/
    o = par_id["regles"]
    dix = "".join(f'<li data-m><a href="{rc}manifeste/#regle-{n}"><span class="gros">{n:02d}</span><b>{T(RULE[n])}</b></a></li>' for n in range(1, 11))
    compteur = ""
    if CFG["SIGNATURES"] >= CFG["SEUIL_SIGNATURES"]:
        compteur = f'<p class="compteur" data-m><span class="gros">{CFG["SIGNATURES"]}</span>personnes ont déjà signé.</p>'
    signer = formulaire(CFG, rc, FL, "regles", "Je signe le manifeste",
                        "Merci {prenom}. Tu fais partie des gens qui préfèrent comprendre plutôt qu'avoir peur.",
                        sans="Tu es d'accord avec ces dix règles ? Dis-le-moi.")
    ecris("/regles/", "10 règles pour vivre avec l'IA · à imprimer et à signer · Isaxio Lab", o["promesse"], f'''
  <section class="page o-couv" data-bloc>
    <p class="o-fil" data-m>Gratuit · une page à imprimer</p>
    <h1 class="titre" data-m>{T(o["nom"])}</h1>
    <p class="chapo" data-m>{T(o["sous_titre"])}</p>
    <div class="actions" data-m><a class="btn rouge" href="{rc}media/ressources/10-regles-isaxio-lab.pdf" download data-umami-event="pdf-10-regles">Télécharger le PDF {FL}</a><a class="btn clair" href="#signer">Je signe {FL}</a></div>
  </section>
  <section class="page bloc" data-bloc>
    {entete("La page", "A4, à imprimer")}
    <div class="apercu">
      <figure data-m><img src="{rc}media/ressources/10-regles-isaxio-lab-apercu.png" alt="Aperçu de la page à imprimer : le manifeste Isaxio Lab, quatre préférences et dix règles pour vivre avec l'IA" width="1240" height="1754" loading="lazy"></figure>
      <div>
        <ol class="dix">{dix}</ol>
        <div class="actions" data-m><a class="btn clair" href="{rc}manifeste/" data-umami-event="regles-manifeste">Lire le manifeste en entier {FL}</a></div>
      </div>
    </div>
  </section>''' + section("Le manifeste", "", "Je signe", signer + compteur, "signer") + section(
        "Pour Instagram", "1080 × 1080", "L'image carrée",
        f'<p class="o-avant" data-m>Les dix règles en une image, à partager si tu veux.</p><a class="btn clair" data-m href="{rc}media/ressources/10-regles-isaxio-lab-1080.png" download data-umami-event="png-10-regles">Télécharger l\'image {FL}</a>') + bloc_quiz(rc, FL))

    # /kits/
    o = par_id["kits"]
    cartes = "".join(
        (f'<article class="boite carte" data-m><p class="rub">En prévente · 15{NBSP}€</p><h3>{T(k["nom"])}</h3><ul class="kit-ex">{"".join(f"<li>{T(e)}</li>" for e in k["exemples"])}</ul>'
         f'<div class="bas"><a class="btn rouge" href="{rc}boutique/kit-parents/" data-umami-event="kits-parents-prevente">Le précommander {FL}</a></div></article>'
         if OUVERTE and k["id"] == "parents" else
         f'<article class="boite carte" data-m><p class="rub">Bientôt</p><h3>{T(k["nom"])}</h3><ul class="kit-ex">{"".join(f"<li>{T(e)}</li>" for e in k["exemples"])}</ul></article>')
        for k in o["kits"])
    form = formulaire(CFG, rc, FL, "kits", o["bouton_formulaire"], o["merci"], sans="Écris-moi son nom en privé.", caches=(),
                      choix={"nom": "kit", "legende": "Le kit que tu veux en premier", "options": [(k["id"], k["nom"]) for k in o["kits"]]})
    ecris("/kits/", "Des kits pour des situations de la vraie vie · Isaxio Lab", o["promesse"], f'''
  <section class="page o-couv" data-bloc>
    <p class="o-fil" data-m>Bientôt · liste d'attente</p>
    <h1 class="titre" data-m>{T(o["nom"])}</h1>
    <p class="chapo" data-m>{T(o["sous_titre"])}</p>
  </section>
  <section class="page bloc" data-bloc>
    {entete("Les quatre kits", "En préparation")}
    <h2 class="vh">Les quatre kits</h2>
    <div class="cartes c4">{cartes}</div>
  </section>''' + section("La liste d'attente", "Un seul choix", T(o["question"]), form, "attente") + bloc_quiz(rc, FL))

    # /quiz/
    live = {x["id"] for x in offres if x["statut"] == "live"}
    profils, utiles = {}, []
    for lettre, p in QUIZ["profils"].items():
        off = {c: [i for i in ids if i in live] for c, ids in p["offres"].items()}
        for ids in off.values():
            utiles += [i for i in ids if i not in utiles]
        profils[lettre] = {"cle": p["cle"], "nom": p["nom"], "texte": typo(p["texte"]), "ct": typo(p["conseils_titre"]),
                           "conseils": [typo(c) for c in p["conseils"]], "regles": [[n, typo(RULE[n])] for n in p["regles"]], "offres": off}
    donnees = {"questions": [{"q": typo(q["q"]), "r": [[typo(t), v] for t, v in q["r"]]} for q in QUIZ["questions"]],
               "profils": profils, "accroches": {i: par_id[i].get("accroche_quiz") for i in utiles if par_id[i].get("accroche_quiz")}}
    for i, a in donnees["accroches"].items():
        donnees["accroches"][i] = typo(a) if isinstance(a, str) else {k: typo(v) for k, v in a.items()}
    gabarits = "".join(f'<template id="o-{i}">{carte_offre(par_id[i], rc, FL, PRIX, CFG, quiz=True)}</template>' for i in utiles)
    form = formulaire(CFG, rc, FL, "quiz", "Recevoir ma fiche", "Merci {prenom}. Ta fiche et les 10 règles arrivent par email.",
                      sans="Je te les envoie en message privé.", discret=True, caches=("profil", "couloir"))
    secret = "Tes réponses ne quittent pas ton navigateur. Si tu remplis ce formulaire, seuls ton profil et ton couloir partent avec ton prénom et ton email." \
        if CFG.get("FORM_ENDPOINT") else "Tes réponses ne quittent pas ton navigateur."
    css_q = open(R + "/_sources/quiz.css", encoding="utf-8").read()
    ecris("/quiz/", "Quel est ton profil face à l'IA ? · le quiz d'Isaxio Lab", par_id["quiz"]["promesse"], f'''
  <section class="page o-couv quiz" id="quiz">
    <h1 class="vh">Quiz : {T(QUIZ["titre"])}</h1>
    <div id="q-intro">
      <p class="etq">Diagnostic gratuit · 8 questions · 2 minutes</p>
      <p class="titre" aria-hidden="true">Quel est ton profil <mark class="sl">face à l'IA</mark>{NBSP}?</p>
      <p class="chapo">Ton profil, trois conseils pour commencer et les deux règles du manifeste qui te parlent. Résultat tout de suite, sans email.</p>
      <div class="boite q-reco">
        <p class="r-h" style="margin-top:0">Tu te reconnais si…</p>
        <ul class="o-liste"><li>Tout le monde en parle et tu ne sais pas par où commencer.</li><li>Tu as essayé ChatGPT une fois, et tu as laissé tomber.</li><li>Tu t'en sers déjà, mais tu ne sais pas toujours si tu peux lui faire confiance.</li></ul>
      </div>
      <div class="actions"><button class="btn rouge" type="button" id="q-go" data-umami-event="quiz-commencer">Je commence le diagnostic {FL}</button></div>
      <p class="note" style="margin-top:18px">Tes réponses ne quittent pas ton navigateur.</p>
      <noscript><p class="chapo" style="margin-top:18px">Ce quiz a besoin de JavaScript. Sans lui, va voir <a href="{rc}gratuit/">les ressources gratuites</a>.</p></noscript>
    </div>
    <form id="q-jeu" hidden>
      <div class="q-tete">
        <p class="rub" id="q-num" aria-live="polite"></p>
        <div class="q-barre" role="progressbar" aria-label="Avancement du quiz" aria-valuemin="0" aria-valuemax="8" aria-valuenow="0"><u></u></div>
      </div>
      <fieldset>
        <legend class="q-titre" id="q-titre" tabindex="-1"></legend>
        <div class="q-rep" id="q-rep"></div>
      </fieldset>
      <div class="q-nav">
        <button class="btn clair" type="button" id="q-retour">Retour</button>
        <button class="btn" type="submit" id="q-suite" disabled>Suivant {FL}</button>
      </div>
    </form>
    <div id="q-res" hidden>
      <p class="o-fil">Ton profil</p>
      <h2 class="titre" id="r-nom" tabindex="-1"></h2>
      <p class="chapo" id="r-texte"></p>
      <div class="r-grille">
        <div>
          <h3 class="r-h" id="r-ct"></h3>
          <ol class="o-pas num" id="r-conseils"></ol>
          <h3 class="r-h">Les règles qui te parlent</h3>
          <div class="o-regles" id="r-regles"></div>
        </div>
        <div>
          <h3 class="r-h">Par où commencer</h3>
          <div id="r-offre"></div>
          <div id="r-second" hidden><h3 class="r-h">Ou bien</h3><div id="r-offre2"></div></div>
        </div>
      </div>
      <div class="r-bas">
        <div class="boite r-boite">
          <h3 class="r-h" style="margin-top:0">Reçois ta fiche <span id="r-fiche-nom"></span> et les 10 règles</h3>
          <div class="actions" style="margin:6px 0 16px"><a class="btn rouge" id="r-fiche" href="{rc}media/ressources/fiche-profil-curieux.pdf" download data-umami-event="quiz-fiche">Télécharger ma fiche {FL}</a></div>
          {form}
          <p class="note" style="margin-top:12px">{T(secret)}</p>
        </div>
        <div class="boite r-boite">
          <h3 class="r-h" style="margin-top:0">Partage ton profil</h3>
          <img id="r-img" alt="" width="1080" height="1350" loading="lazy">
          <div class="actions">
            <a class="btn" id="r-dl" download data-umami-event="quiz-image">Télécharger mon image {FL}</a>
            <button class="btn clair" type="button" id="r-copie" data-umami-event="quiz-copie">Copier le lien du quiz</button>
          </div>
          <p class="note" id="r-copie-ok" role="status" style="margin-top:10px"></p>
        </div>
      </div>
      <div class="actions"><button class="btn clair" type="button" id="q-refaire">Refaire le quiz</button><a class="btn clair" href="{rc}gratuit/">Toutes les ressources gratuites {FL}</a></div>
    </div>
  </section>
  {gabarits}
  <script type="application/json" id="q-donnees">{json.dumps(donnees, ensure_ascii=False).replace("</", "<\\/")}</script>''',
          css=css_q, scripts=f'<script src="quiz.js"></script>\n')

    # la boutique (brouillon tant que BOUTIQUE_OUVERTE est faux)
    import boutique as B
    pages.update(B.fabrique(R, o_, sys.modules[__name__], offres, CFG, PRIX, SITE))

    # plan du site : seulement les pages publiées (live et waitlist)
    publiees = ["/", "/manifeste/"]
    for x in offres:
        p = x.get("page", "").split("#")[0]
        if p and x["statut"] in ("live", "waitlist") and p not in publiees:
            publiees.append(p)
    plan = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
        "".join(f"  <url><loc>{SITE}{p}</loc></url>\n" for p in publiees) + "</urlset>\n"
    open(R + "/sitemap.xml", "w", encoding="utf-8").write(plan)
    return pages, publiees
