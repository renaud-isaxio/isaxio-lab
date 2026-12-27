#!/usr/bin/env python3
"""Pages du catalogue de lab.isaxio.com, fabriquées à partir de _content/offres.json.
Appelé par construire.py. Aucun prix interne ne sort d'ici tant que afficher_prix vaut false."""
import json, sys, os, re, html as H
import vente as V
import kits as KT
import famille as FM

DATES = []
BOUTON_DIAG = "Fais ton diagnostic IA gratuit (2 min)"   # le même libellé partout
TEMOINS = []

SITE = "https://lab.isaxio.com"
NBSP = " "
MENTION = "Zéro spam. Ton email sert seulement à t'envoyer ce que tu as demandé. Désinscription en un clic. Détails dans la "
CASE = "J'accepte de recevoir ce que j'ai demandé, puis quelques emails d'Isaxio Lab (désinscription en un clic)"
MERCI = "C'est noté, {prenom}. Regarde ta boîte mail (et les indésirables, au cas où)."
COULOIR = {"toi": "Pour toi", "entreprise": "Pour ton entreprise", "commun": "Gratuit"}
NOUS = [
    "On s'appelle Renaud et Karim. Avant Isaxio, on a mené de grands projets digitaux pendant quinze ans, chez Accenture, Groupe M6, Canal+ et BPCE.",
    "Aujourd'hui, l'IA fait partie de notre travail de tous les jours. Renaud explique l'IA en vidéo sur Instagram et anime le cours du mercredi midi. Karim accompagne surtout les dirigeants et leurs équipes.",
]


REPORTABLES = ("cours-mercredi", "coaching", "pack-coaching")   # les offres couvertes par la règle des 48 h (CGV, article 4)
COURS = {}       # l'offre du cours du mercredi (remplie par charge)


def charge(R):
    global TEMOINS, COURS
    KT.charge(R)
    FM.charge(R)
    def lis(nom):
        return json.load(open(f"{R}/_content/{nom}.json", encoding="utf-8"))
    offres = lis("offres")["offres"]
    TEMOINS = lis("temoignages")["temoignages"]
    V.METHODE.clear(); V.METHODE.update(lis("methode"))
    chemin = f"{R}/_content/prix-internes.json"
    prix = json.load(open(chemin, encoding="utf-8")) if os.path.exists(chemin) else {}
    cfg = lis("config")
    COURS = next(o for o in offres if o["id"] == "cours-mercredi")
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


def prix_public(o, PRIX=None):
    """Règle d'or (brief du 22/12/2026) : un prix ne s'affiche que s'il correspond au lien de paiement en place.
    lien_stripe vide : prix_actuel_affiche (ancien prix, ancien lien) ou rien. lien_stripe rempli : le nouveau prix.
    Offres sur devis (vers_scan) : le prix seulement quand afficher_prix vaut true (accord de Karim). Renvoie (montant, unité) ou None."""
    if not o.get("afficher_prix"):
        return None
    if "prix" not in o and o.get("prix_interne") is not None:   # produits de la boutique (brouillon), ancien format
        return o["prix_interne"], o.get("prix_unite", "")
    m = o.get("prix") if (o.get("lien_stripe") or o.get("vers_scan")) else o.get("prix_actuel_affiche")
    if m is None:
        return None
    return m, o.get("prix_unite", "")


def prix_texte(o, PRIX=None):
    """« 29 € », « 990 € HT », ou None."""
    p = prix_public(o, PRIX)
    if not p:
        return None
    return o.get("prix_libelle") if o.get("vers_scan") and o.get("prix_libelle") else f"{p[0]}{NBSP}€"


def lien_paiement(o, racine):
    """Où mène le bouton qui paie : la page du cours (choix du mercredi) pour le cours, sinon le lien Stripe de l'offre. None si rien n'est en place."""
    if o.get("reservation"):
        return lien(racine, o["reservation"])
    return o.get("lien_stripe") or None


def bonus_actif(o, aujourdhui=None):
    import datetime as dt
    b = o.get("bonus") or {}
    if not b.get("texte") or not b.get("date_limite"):
        return None
    if (aujourdhui or dt.date.today()).isoformat() > b["date_limite"]:
        return None
    return b


def date_fr(iso):
    import datetime as dt
    d = dt.date.fromisoformat(iso[:10])
    return f"{['lundi','mardi','mercredi','jeudi','vendredi','samedi','dimanche'][d.weekday()]} {d.day}{'er' if d.day == 1 else ''} {V.MOIS[d.month - 1]} {d.year}"


def bloc_bonus(o, cls="bonus-c"):
    """Bonus et date limite réelle. Le navigateur le cache aussi après la date (data-fin), sans reconstruire le site."""
    b = bonus_actif(o)
    if not b:
        return ""
    return f'<p class="{cls}" data-fin="{b["date_limite"]}" data-m><b>Bonus</b> {T(b["texte"].replace("{date}", date_fr(b["date_limite"])))}</p>'


def bloc_places(o, CFG):
    if o["id"] == "cours-mercredi":
        return V.places(CFG)
    n = o.get("places")
    return f'<p class="places" data-m>{int(n)} places par session.</p>' if n else ""


def bloc_garantie(o, CFG):
    if not CFG.get("GARANTIE") or not o.get("garantie"):
        return ""
    return f'<p class="garantie" data-m>{V.icone("shield-check")}<span><b>Satisfait ou remboursé.</b> {T(o["garantie"])}</span></p>'


def menu(racine):
    return [(racine + "quiz/", "Le diagnostic"), (racine + "kits/", "Les kits"), (racine + "#formules", "Les formules"), (racine + "gratuit/", "Gratuit"),
            (racine + "famille/", "Pour mes parents"), (racine + "pro/", "Pour les pros"), (racine + "#contact", "M'écrire")]


# ───────────────────────── composants

FLECHE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'


def libelle_cours(d):
    pc = prix_texte(COURS)
    return f"Cours du mercredi {d.day}{'er' if d.day == 1 else ''} {V.MOIS[d.month - 1]}, 12 h, en visio. 1 h" + (f", {pc}." if pc else ".")


def CTA_COURS(racine, evt):
    """L'appel principal du site (brief refonte) : le prochain cours, sa date, son prix, paiement direct.
    La date vient de PROCHAIN_COURS (config.json) puis des mercredis suivants. vente.js la remet à jour dans le navigateur."""
    d = DATES[0] if DATES else None
    if COURS.get("lien_stripe") and d:
        href = f'{COURS["lien_stripe"]}?client_reference_id=mercredi-{d.isoformat()}'
    else:
        href = f"{racine}ia-au-quotidien/#resa"
    lib = T(libelle_cours(d)) if d else "Le cours du mercredi midi"
    return (f'<a class="btn rouge cta" href="{href}" data-resa-date="{d.isoformat() if d else ""}" data-umami-event="{evt}-cours">'
            f'<span class="cta-l" data-cta-libelle>{lib}</span><b>Je réserve {FLECHE}</b></a>')

def bouton_carte(o, racine, FL, PRIX, CFG, evt, classe="btn rouge", par_id=None):
    """Le bouton qui paie directement (« Je réserve ma place · 29 € »), sinon « Écris-moi en privé pour réserver »."""
    pt = prix_texte(o, PRIX)
    if o.get("vers_scan") and CFG.get("SCAN_URL"):  # 23/12 : tout chemin vers le scan ouvre directement l'agenda
        return f'<a class="{classe}" href="{A(CFG["SCAN_URL"])}" target="_blank" rel="noopener" data-umami-event="{evt}-{o["id"]}">{T(o["bouton_paiement"])} {FL}</a>'
    if o.get("vers_scan"):
        return f'<a class="{classe}" href="{lien(racine, "/pro/#scan")}" data-umami-event="{evt}-{o["id"]}">{T(o["bouton_paiement"])} {FL}</a>'
    r = o.get("cta_reservation")
    if r:
        if CFG.get(r["config"]):
            return f'<a class="{classe}" href="{A(CFG[r["config"]])}" target="_blank" rel="noopener" data-umami-event="{evt}-{o["id"]}">{T(r["label"])} {FL}</a>'
        return f'<a class="{classe}" href="{A(ecrire(CFG, o["nom_carte"]))}" data-umami-event="{evt}-{o["id"]}-ecris">{T("Écris-moi en privé pour réserver")} {FL}</a>'
    cible = lien_paiement(o, racine)
    if cible and pt:
        return f'<a class="{classe}" href="{A(cible)}" data-umami-event="{evt}-{o["id"]}-paiement">{T(o.get("bouton_paiement", "Je réserve") + " · " + pt)} {FL}</a>'
    return f'<a class="{classe}" href="{A(ecrire(CFG, o["nom_carte"]))}" data-umami-event="{evt}-{o["id"]}-ecris">{T("Écris-moi en privé pour réserver")} {FL}</a>'


PAR_ID = {}


def carte_offre(o, racine, FL, PRIX, CFG, quiz=False):
    """Carte d'une formule (brief du 22/12/2026, §3.2) : badge, prix, titre qui promet un résultat, phrase,
    « Tout ce que tu reçois », bonus, places, garantie, bouton qui paie directement."""
    pt = prix_texte(o, PRIX)
    if pt:
        pastille = f'<span class="prix-p">{T(pt)}<span class="vh"> {T(prix_public(o)[1])}</span></span>'
    elif o.get("offert"):
        pastille = ""   # le badge dit déjà « Offert »
    elif o.get("vers_scan"):
        pastille = '<span class="prix-p txt">Sur devis</span>'
    elif o.get("session"):
        pastille = f'<span class="prix-p txt">{T(o["session"]["nom"])}</span>'
    else:
        pastille = ""
    avant = " avant" if o.get("en_avant") and not quiz else ""
    acc = '<p class="mot acc" hidden></p>' if quiz else ""
    recois = "".join(f"<li>{T(x)}</li>" for x in o.get("recois_liste", []))
    sous = ""
    if o["id"] == "coaching":
        pack = PAR_ID.get("pack-coaching", {})
        pp = prix_texte(pack) if pack.get("lien_stripe") else None
        sous = f'<p class="sous-c" data-m>{T("Envie d" + chr(39) + "un vrai suivi ?")} <a href="{lien(racine, "/coaching/#pack")}" data-umami-event="carte-pack">{T("Le pack 3 coachings" + (", " + pp if pp else ""))}</a></p>'
    extra = bloc_bonus(o) + bloc_places(o, CFG) + bloc_garantie(o, CFG) + sous if not quiz else bloc_bonus(o)
    regle = V.report(typo) if o["id"] in REPORTABLES else ""
    dates = V.pastilles_dates(racine, DATES) if o["id"] == "cours-mercredi" and DATES and not quiz else ""
    return f'''<article class="boite carte{avant}">
          <div class="haut-c"><span class="badge">{T(o.get("badge") or o.get("rubrique", ""))}</span>{pastille}</div>
          <p class="nom-o"><a href="{A(lien(racine, o["page"]))}" data-umami-event="{"quiz" if quiz else "accueil"}-detail-{o["id"]}">{T(o["nom_carte"])}</a></p>
          <h3>{T(o.get("titre_carte") or o["nom_carte"])}</h3>{acc}
          <p class="pro">{T(o.get("phrase_carte") or o["promesse"])}</p>
          <p class="tr">Tout ce que tu reçois</p>
          <ul class="coches">{recois}</ul>{extra}
          <div class="bas">{bouton_carte(o, racine, FL, PRIX, CFG, "quiz" if quiz else "accueil")}</div>{regle}{dates}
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
             "kits": "Les kits", "quiz": "Le diagnostic", "atelier": "L'atelier gratuit"}.get(sujet, sujet)
    return f'mailto:{CFG["EMAIL"]}' + (f'?subject={quote("Isaxio Lab · " + sujet)}' if sujet else "")


def formulaire(CFG, racine, FL, source, bouton, merci=MERCI, sans="", discret=False, caches=(), choix=None, classe_btn="btn rouge", ouvre="", branche=True):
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
        req = "" if choix.get("facultatif") else " required"
        radios = "".join(f'<label><input type="radio" name="{choix["nom"]}" value="{A(v)}"{req}> {T(t)}</label>' for v, t in choix["options"])
        leg = T(choix["legende"]) + (' <small>(facultatif)</small>' if choix.get("facultatif") else "")
        bloc_choix = f'<fieldset><legend>{leg}</legend>{radios}</fieldset>'
    i = "f-" + (ouvre or source)
    o_ = f' data-ouvre="{A(ouvre)}"' if ouvre else ""
    if not branche:   # le Worker en ligne ne connaît pas encore cette source : un aperçu, qui n'envoie rien (controles.py bloque la mise en ligne)
        o_ += " data-apercu-seul"
    return f'''<form class="fx" id="{i}" method="post" action="{A(CFG["FORM_ENDPOINT"])}" data-merci="{A(typo(merci))}"{o_}>
        {champs_caches}
        <p class="piege" aria-hidden="true"><label>Laisse ce champ vide <input type="text" name="site_web" tabindex="-1" autocomplete="off"></label></p>
        {bloc_choix}
        <label for="{i}-p">Prénom <input type="text" id="{i}-p" name="prenom" autocomplete="given-name" required></label>
        <label for="{i}-e">Email <input type="email" id="{i}-e" name="email" autocomplete="email" required></label>
        <label class="coche" for="{i}-n"><input type="checkbox" id="{i}-n" name="consentement" value="oui" required> <span>{T(CASE)}</span></label>
        <button class="{classe_btn}" type="submit">{T(bouton)} {FL}</button>
        <p class="erreur" role="alert" hidden>Oups, ça n'est pas passé. <a href="{ecr}">Écris-moi en privé</a>.</p>
        <p class="note">{T(MENTION)}<a href="{racine}confidentialite/">politique de confidentialité</a>.</p>
      </form>
      <p class="fx-merci" role="status" tabindex="-1" hidden></p>'''


def entete(rub, droite=""):
    d = f"<span>{T(droite)}</span>" if droite else ""
    return f'<div class="entete" data-m><p class="rub">{T(rub)}</p>{d}</div>'


def benefices(liste):
    return '<div class="o-benef">' + "".join(
        f'<div data-m><span class="gros">{n}</span><b>{T(b)}</b></div>' for n, b in enumerate(liste, 1)) + "</div>"


def deroule(o, num=False):
    lis = "".join(f'<li data-m><span>{T(e["duree"])}</span><div>{("<b>" + T(e["titre"]) + "</b> ") if e.get("titre") else ""}{T(e["t"])}</div></li>' for e in o["deroule"])
    return f'<ol class="o-pas{" num" if num else ""}">{lis}</ol>'


def liste(items):
    return '<ul class="o-liste">' + "".join(f"<li data-m>{T(x)}</li>" for x in items) + "</ul>"


def bloc_sauras(o):
    """« Ce que tu sauras faire », propre à chaque offre (champ sauras d'offres.json)."""
    if not o.get("sauras"):
        return ""
    return f'''
  <section class="page bloc" data-bloc>
    {V.etiquette("Après")}
    <div class="o-2col">
      <div><h2 class="t3" data-m>{V.surligne("Ce que tu sauras [faire]")}</h2></div>
      <div>{V.sauras([typo(x) for x in o["sauras"]])}</div>
    </div>
  </section>'''


def indexe(R, publiees):
    """Seules les pages du plan du site sont ouvertes aux moteurs de recherche. Brouillons, pages merci et espace privé restent en noindex."""
    for p in publiees:
        f = R + p + "index.html"
        doc = open(f, encoding="utf-8").read()
        doc = doc.replace('<meta name="robots" content="noindex,nofollow">', '<meta name="robots" content="index,follow">')
        if 'rel="canonical"' not in doc:
            doc = doc.replace('<meta name="robots" content="index,follow">', f'<meta name="robots" content="index,follow">\n<link rel="canonical" href="{SITE}{p}">', 1)
        open(f, "w", encoding="utf-8").write(doc)


def redirection(R, chemin, cible="/"):
    """Ancienne adresse : page minimale, noindex, qui renvoie tout de suite ailleurs (l'accueil par défaut).
    /manifeste/ et /regles/ (manifeste retiré le 22/12/2026), /seance/ → /coaching/, /cohorte/ → /programme/."""
    ext = cible.startswith("http")
    rc = cible if ext else "../" * chemin.strip("/").count("/") + "../" + cible.lstrip("/")
    doc = f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<meta http-equiv="refresh" content="0; url={rc}">
<link rel="canonical" href="{cible if ext else SITE + cible}">
<title>Isaxio Lab</title>
<style>body{{font:500 18px/1.5 system-ui,sans-serif;background:#ebe7de;color:#17130f;display:grid;place-items:center;min-height:100vh;margin:0}}a{{color:#b82a20;font-weight:800}}</style>
</head>
<body>
<p><a href="{rc}">{"Aller à l" + chr(39) + "accueil" if cible == "/" else "Continuer"}</a></p>
<script>location.replace("{rc}")</script>
</body>
</html>
'''
    os.makedirs(R + chemin, exist_ok=True)
    open(R + chemin + "index.html", "w", encoding="utf-8").write(doc)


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
    """Le bouton principal d'une page d'offre : le même que celui de sa carte."""
    return bouton_carte(o, racine, FL, PRIX, CFG, o["id"], classe)


def bloc_prix(o, racine, FL, PRIX, CFG):
    pt = prix_texte(o, PRIX)
    if pt:
        gauche = f'<span class="gros">{T(pt)}<small>{T(prix_public(o)[1])}</small></span>'
    elif o.get("offert"):
        gauche = '<span class="mot">Offert, sans engagement.</span>'
    elif o.get("session"):
        gauche = f'<span class="mot">{T(o["session"]["nom"] + ", " + str(o["places"]) + " places.")}</span>'
    else:
        gauche = '<span class="mot">Sur devis.</span>'
    return f'<div class="boite o-prix" data-m>{gauche}{bouton(o, racine, FL, PRIX, CFG)}</div>' + (V.report(typo) if o["id"] in REPORTABLES else "")


def bloc_quiz(racine, FL):
    return f'''
  <section class="page bloc" data-bloc>
    <div class="o-quiz"><div>
      <p class="phrase" data-m>Tu hésites encore{NBSP}? <i>Fais ton diagnostic.</i></p>
      <div class="hesite" data-m><a class="btn clair" href="{racine}quiz/" data-umami-event="bas-quiz">{T(BOUTON_DIAG)} {FL}</a>
      <a class="lien-lettre" href="{KT.LAB_LETTRE}bas" target="_blank" rel="noopener" data-umami-event="bas-lettre">Ou reçois la lettre du jeudi, gratuite</a></div>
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


def couverture(o, racine, FL, PRIX, CFG, fil=None, h="h1", second=None, preuve=None):
    """Haut d'une page d'offre : étiquette, titre surligné, sous-titre, deux boutons, ligne de preuve, trois bénéfices, puis les bulles."""
    et = o.get("etiquette") or fil or f'{o.get("couloir_libelle") or COULOIR[o["couloir"]]} · {o["format"]}'
    if second is None:
        second = f'<a class="btn clair" href="{racine}quiz/" data-umami-event="{o["id"]}-quiz">{T(BOUTON_DIAG)}</a>'
    return f'''
  <section class="page o-couv" data-bloc>
    {V.etiquette(typo(et))}
    <{h} class="titre" data-m>{V.surligne(typo(o.get("titre_surligne") or o["nom"]))}</{h}>
    <p class="chapo" data-m>{T(o["sous_titre"])}</p>
    <div class="actions" data-m>{bouton(o, racine, FL, PRIX, CFG)}{second}</div>
    <p class="preuve o-preuve" data-m>{T(preuve or V.PREUVE_COURTE)}</p>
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


def corps_offre(o, racine, FL, PRIX, CFG, num=False, apres_recois="", avant_faq="", suite=""):
    """La trame commune d'une page d'offre, sans la couverture : ce que tu sauras faire, déroulé, ce que tu reçois, pour qui, témoignages, questions, clôture sombre."""
    s = bloc_sauras(o)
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
    pt = prix_texte(o, PRIX)
    texte = T(o["nom_carte"]) + (f" · {T(pt)}" if pt else "")
    s += V.barre_mobile(texte, "#reserver", "Réserver" if p else "On en parle", f'{o["id"]}-barre')
    return s + bloc_quiz(racine, FL)


def suite_kit(ident, racine, FL):
    """Après une checklist débloquée : le kit qui prolonge le sujet."""
    K = sys.modules[__name__]
    if ident == "checklist-jouet":
        return KT.lien_kit(K, racine, FL, "devoirs", "checklist-jouet", "Et pour les devoirs, les écrans et les compagnons IA ?")
    if ident == "checklist-donnees":
        return KT.lien_kit(K, racine, FL, "papiers", "checklist-donnees", "Tes papiers avec l'IA, sans rien dévoiler.")
    return KT.lien_vote(K, racine, FL, "checklist-voix", "On prépare un kit pour protéger tes parents.", "Vote pour lui, il sortira plus vite.")


def fiche_checklist(o, racine, FL, CFG, h="h2", ident=None):
    """Checklist gratuite (brief refonte) : titre et intro visibles, les points et le PDF se débloquent contre un prénom et un email.
    Le PDF part aussi par email (fonction serveur, source gratuit-…). Sans adresse d'envoi, rien n'est verrouillé."""
    c = o["checklist"]
    ident = ident or o["ancre"]
    intro = f'<p class="intro" data-m>{T(c["intro"])}</p>' if c["intro"] else ""
    pts = "".join(f'<li><span class="gros">{k}</span><div><b>{T(p["t"])}</b><p>{T(p["d"])}</p></div></li>' for k, p in enumerate(c["points"], 1))
    apres = f'<p class="apres">{T(c["apres"])}</p>' if c["apres"] else ""
    pdf = f'{racine}media/ressources/{o["fichier"]}.pdf'
    verrou = bool(CFG.get("FORM_ENDPOINT"))
    form = formulaire(CFG, racine, FL, "gratuit-" + o["ancre"], "Je débloque la checklist",
                      "C'est débloqué, {prenom}. La checklist est juste en dessous, et une copie arrive dans ta boîte mail.",
                      sans="Pour la recevoir :", ouvre="v-" + ident) if verrou else ""
    porte = f'<div class="sous-form" data-m><h3>{T("Débloque les " + str(len(c["points"])) + " points, gratuitement")}</h3>{form}</div>' if verrou else ""
    return f'''
    <article class="boite fiche-c" id="{ident}" data-bloc>
      <p class="rub" data-m>Checklist · {T(o["format"])}</p>
      <{h} data-m>{T(c["titre"])}</{h}>
      {intro}{porte}
      <div class="verrou" id="v-{ident}" data-verrou{" hidden" if verrou else ""}>
      <ol>{pts}</ol>
      {apres}
      <p class="pied-c">{T(c["pied"])}</p>
      <div class="actions"><a class="btn" href="{pdf}" download data-umami-event="pdf-{o["fichier"]}">Télécharger le PDF {FL}</a></div>
      {suite_kit(o["id"], racine, FL)}
      </div>
      {FM.encart_voix(sys.modules[__name__], racine, FL) if o["id"] == "checklist-voix" else ""}
    </article>'''


def bloc_lien(o, racine, FL, rub):
    return f'''
    <article class="boite fiche-c" id="{o["id"]}" data-bloc>
      <p class="rub" data-m>{T(rub)}</p>
      <h2 data-m>{T(o["nom"])}</h2>
      <p class="intro" data-m>{T(o["promesse"])}</p>
      <div class="actions" data-m><a class="btn" href="{A(lien(racine, o["page"]))}" data-umami-event="gratuit-{o["id"]}">{T(o["cta"]["label"])} {FL}</a></div>
    </article>'''


# ───────────────────────── accueil : formules et ressources gratuites

def accueil_formules(offres, FL, PRIX, CFG):
    """L'accueil parle aux particuliers (brief refonte) : cours, programme, coaching, carte cadeau. Les pros ont leur page, /pro/."""
    par_id = {o["id"]: o for o in offres}
    cartes = "".join(carte_offre(par_id[i], "", FL, PRIX, CFG) for i in ("cours-mercredi", "programme", "coaching", "cadeau") if par_id[i]["statut"] == "live")
    return f'''
  <section class="page bloc" id="formules" data-bloc>
    {V.etiquette("Ton parcours")}
    <h2 class="t2" data-m>Par où <mark class="sl">commencer</mark>{NBSP}?</h2>
    <p class="chapo" data-m style="margin-top:18px">{T("Un pas après l'autre. Tu t'arrêtes quand tu veux.")}</p>
    {parcours(par_id)}
    <h3 class="t3 sous-t" data-m>{T("Le détail des formules")}</h3>
    {KT.bloc_accueil(sys.modules[__name__], FL)}
    <div class="cartes c2 formules-acc" style="margin-top:clamp(22px,3vw,36px)">{cartes}</div>
    <div class="encart-pro" data-m><p>{T("Tu diriges une équipe ?")}<small>{T("Scan offert, accompagnement d'un mois, demi-journée d'équipe et Axio.")}</small></p><a class="btn clair" href="pro/" data-umami-event="accueil-encart-pro">{T("C'est par ici")} {FL}</a></div>
  </section>
'''


def parcours(par_id):
    """L'échelle des offres en quatre pas (brief du 26/12/2026). Les prix suivent la règle d'or : prix_texte."""
    px = lambda i: prix_texte(par_id[i])
    a = lambda u, evt, t: f'<a href="{u}" data-umami-event="parcours-{evt}">{T(t)}</a>'
    pas = [("Fais le point", "Gratuit", a("quiz/", "diagnostic", "Le diagnostic IA, 2 minutes"), "Tu sais où tu en es, et par quoi commencer."),
           ("Lance-toi", px("cours-mercredi"), a("ia-au-quotidien/", "cours", "Le cours du mercredi midi"), T("Une heure en visio pour prendre les 3 réflexes. Tu préfères avancer seul ?") + " " + a("kits/", "kits", f"Les kits, dès {KT.mini()} €")),
           ("Prends l'habitude", px("programme"), a("programme/", "programme", "Le programme de 4 semaines"), T("Un live par semaine, sur tes vrais dossiers. En tête-à-tête ?") + " " + a("coaching/", "coaching", "Le coaching" + (f", {px('coaching')}" if px("coaching") else ""))),
           ("Reste à jour", "Bientôt", a("cercle/", "cercle", "Le Cercle Isaxio"), "Le rendez-vous du mois, quand tu sais déjà t'en servir.")]
    lis = "".join(f'<li data-m{" class=" + chr(34) + "ici" + chr(34) if k == 2 else ""}><p class="pc-h"><span>{k}<i class="vh">.</i></span><b>{T(p or "Sur demande")}</b></p><h3>{T(t)}</h3><p class="pc-o">{l}</p><p>{d if "<a" in d else T(d)}</p></li>'
                  for k, (t, p, l, d) in enumerate(pas, 1))
    return f'<ol class="parcours">{lis}</ol>'


def bloc_lettre(FL, evt):
    return (f'<div class="encart-pro" data-m><p>{T("La lettre du jeudi")}<small>{T("Chaque jeudi à 8 h, une grande question sur l" + chr(39) + "IA, des faits vérifiés et un réflexe à tester le soir même. Gratuite, désinscription en un clic.")}</small></p>'
            f'<a class="btn clair" href="{KT.LAB_LETTRE}{evt}" target="_blank" rel="noopener" data-umami-event="{evt}-lettre">{T("Je reçois la lettre")} {FL}</a></div>')


def accueil_gratuit(offres, FL, CFG):
    par_id = {o["id"]: o for o in offres}
    cartes = "".join(carte_ressource(par_id[i], "", FL) for i in ("quiz", "checklist-voix", "atelier-gratuit") if par_id[i]["statut"] in ("live", "waitlist"))
    return f'''
  <section class="page bloc" id="gratuit" data-bloc>
    {V.etiquette("Gratuit")}
    <h2 class="t2" data-m>Commence <mark class="sl">gratuitement</mark></h2>
    <p class="chapo" data-m style="margin-top:18px">{T("Commence par là. Si ça te parle, rejoins-moi un mercredi midi.")}</p>
    <div class="cartes c2 gratuit-acc" style="margin-top:clamp(22px,3vw,36px)">{cartes}</div>
    <div class="actions" data-m><a class="btn clair" href="gratuit/" data-umami-event="accueil-gratuit">Toutes les ressources {FL}</a></div>
    {bloc_lettre(FL, "accueil")}
  </section>
'''



THEMES = [
    {"chemin": "/voix-clonee/", "etiquette": "Voix clonée", "titre": "La voix d'un proche au téléphone ? [Méfie-toi.]",
     "probleme": "Aujourd'hui, quelques secondes d'une vidéo suffisent pour imiter une voix. Des escrocs s'en servent pour appeler un parent avec la voix de son enfant, et réclamer de l'argent en urgence.",
     "reflexe": "Au moindre doute, tu raccroches et tu rappelles la personne sur son numéro habituel.",
     "ressource": "checklist-voix", "titre_page": "Voix clonée au téléphone : les bons réflexes · Isaxio Lab"},
    {"chemin": "/donnees/", "etiquette": "Tes données", "titre": "Tu confies quoi à [ton IA] ?",
     "probleme": "Ce que tu tapes dans un assistant IA peut être gardé, relu, ou servir à l'entraîner. Une fois envoyé, tu ne le récupères plus.",
     "reflexe": "Ne donne jamais à une IA ce que tu ne donnerais pas à un inconnu, comme un mot de passe, un numéro de carte ou un dossier médical.",
     "ressource": "checklist-donnees", "titre_page": "Tes données et l'IA : quoi lui confier · Isaxio Lab"},
    {"chemin": "/enfants/", "etiquette": "Tes enfants", "titre": "L'IA et [tes enfants]",
     "probleme": "Tes enfants croisent déjà l'IA, dans leurs devoirs, leurs jeux et parfois leurs jouets. Elle répond sur un ton très sûr, même quand elle se trompe.",
     "reflexe": "La première fois, assieds-toi à côté d'eux, et apprenez ensemble à vérifier ce qu'elle dit.",
     "ressource": "checklist-jouet", "titre_page": "L'IA et tes enfants : les bons réflexes · Isaxio Lab"},
]

# ───────────────────────── fabrication des pages

def fabrique(R, o_):
    haut, tete, pied, FL = (o_[k] for k in ("haut", "tete", "pied", "FL"))
    offres, CFG, QUIZ, PRIX = charge(R)
    par_id = {o["id"]: o for o in offres}
    PAR_ID.clear(); PAR_ID.update(par_id)
    rc = "../"
    CSS = f'<link rel="stylesheet" href="{rc}catalogue.css">\n'
    pages = {}

    def ecris(chemin, titre, desc, corps, css="", scripts=""):
        url = SITE + chemin
        r = "../" * chemin.strip("/").count("/") + "../"   # /merci/cours/ est à deux niveaux
        doc = haut(r, titre, desc, url, css, f'<link rel="stylesheet" href="{r}catalogue.css">\n') + tete(r, menu(r), r) + "\n<main>" + corps + "\n</main>\n" + pied(r) + \
            f'<script src="{r}lab.js"></script>\n<script src="{r}catalogue.js"></script>\n{scripts}</body>\n</html>\n'
        os.makedirs(R + chemin, exist_ok=True)
        open(R + chemin + "index.html", "w", encoding="utf-8").write(doc)
        pages[chemin] = doc

    kw = dict(racine=rc, FL=FL, PRIX=PRIX, CFG=CFG)

    # /coaching/ (ex-/seance/, qui y renvoie) avec le pack 3 coachings
    o, pk = par_id["coaching"], par_id["pack-coaching"]
    pt_pack = prix_texte(pk) if pk.get("lien_stripe") else None
    btn_pack = (f'<a class="btn clair" href="{A(pk["lien_stripe"])}" data-umami-event="pack-paiement">{T(pk["bouton_paiement"] + " · " + pt_pack)} {FL}</a>' if pt_pack
                else f'<a class="btn clair" href="{A(ecrire(CFG, "Le pack 3 coachings"))}" data-umami-event="pack-ecris">{T("Écris-moi en privé pour le pack")} {FL}</a>')
    pack = f'''
  <section class="page bloc" id="pack" data-bloc>
    {V.etiquette("Le pack · 3 coachings")}
    <div class="o-2col">
      <div><h2 class="t3" data-m>{V.surligne(typo(o["pack"]["titre"]))}</h2></div>
      <div><p class="o-avant" data-m style="margin:0 0 16px">{T(o["pack"]["phrase"])}</p><ul class="recois-l">{"".join(f"<li data-m>{T(x)}</li>" for x in pk["recois_liste"])}</ul>
      <div class="milieu" data-m>{btn_pack}</div></div>
    </div>
  </section>'''
    ecris("/coaching/", "Coaching individuel · une heure rien que pour toi · Isaxio Lab", o["promesse"],
          couverture(o, **kw, second=f'<a class="btn clair" href="#pack" data-umami-event="coaching-pack-haut">Voir le pack 3 coachings</a>') + V.methode(typo) + corps_offre(o, **kw, avant_faq=pack,
            suite=f'<div class="o-suite" data-m><a class="btn clair" href="{rc}ia-au-quotidien/">Tu préfères un cours en groupe{NBSP}? Le mercredi midi {FL}</a></div>'))
    redirection(R, "/seance/", "/coaching/")

    # /cadeau/
    o = par_id["cadeau"]
    lr = o["lien_ressource"]
    voix = f'<p class="o-avant" data-m style="margin:22px 0 14px">{T(lr["texte"])}</p><a class="btn clair" data-m href="{A(lien(rc, lr["url"]))}" data-umami-event="cadeau-voix">{T(lr["label"])} {FL}</a>'
    ecris("/cadeau/", "Offre l'IA à tes parents · la carte cadeau d'Isaxio Lab", o["promesse"],
          couverture(o, **kw, second=f'<a class="btn clair" href="{A(lien(rc, lr["url"]))}" data-umami-event="cadeau-voix-haut">{T(lr["label"])}</a>') + corps_offre(o, num=True, apres_recois=voix, **kw))

    # /equipes/
    o = par_id["atelier-equipe"]
    haut_eq = couverture(o, **kw, second=f'<a class="btn clair" href="{rc}dirigeants/#parcours" data-umami-event="equipes-parcours-haut">Voir le parcours dirigeant</a>')
    haut_eq = haut_eq.replace(bouton(o, **kw), bouton_carte(par_id["scan"], rc, FL, PRIX, CFG, "equipes-haut"), 1)
    ecris("/equipes/", "L'atelier d'équipe · Isaxio Lab", o["promesse"],
          haut_eq + corps_offre(o, **kw,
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
    qui_on_est += KT.bloc_metiers(sys.modules[__name__], rc, FL, "dirigeants")
    corps = f'''
  <section class="page o-couv" id="scan" data-bloc>
    {V.etiquette(typo(s["etiquette"]))}
    <h1 class="titre" data-m>{V.surligne(typo(s["titre_surligne"]))}</h1>
    <p class="chapo" data-m>{T(s["sous_titre"])}</p>
    <div class="actions" data-m>{bouton(s, **kw)}<a class="btn clair" href="#parcours">Voir le parcours</a></div>
    <p class="preuve o-preuve" data-m>{T(V.PREUVE_COURTE)}</p>
    {benefices(s["benefices"])}
  </section>''' + bloc_bulles(s) + f'''
  <section class="page bloc" id="calcul" data-bloc>
    {V.etiquette("Calcule")}
    <h2 class="t2" data-m>Ce que la paperasse <mark class="sl">te coûte</mark></h2>
    {V.simulateur_paperasse(bouton(s, **kw))}
  </section>''' + section("Le scan", s["format"], T(s["deroule_titre"]), deroule(s)) + f'''
  <section class="page bloc" id="parcours" data-bloc>
    {entete("Le parcours dirigeant", o["format"])}
    <h2 class="titre" data-m style="font-size:clamp(40px,7.4vw,108px)">{T(o["nom"])}</h2>
    <p class="chapo" data-m style="margin-top:clamp(18px,2.4vw,30px);font-size:clamp(20px,2vw,26px)">{T(o["sous_titre"])}</p>
    {benefices(o["benefices"])}
  </section>''' + corps_offre(o, **kw, avant_faq=qui_on_est,
        suite=f'<div class="o-suite" data-m><a class="btn clair" href="{rc}equipes/" data-umami-event="dirigeants-equipes">Pour ton équipe{NBSP}: l\'atelier {FL}</a><a class="btn clair" href="https://axio-assistant.com/" data-umami-event="dirigeants-axio">Et quand tu veux passer à l\'action{NBSP}: Axio {FL}</a></div>')
    ecris("/dirigeants/", "Dirigeants · le scan IA offert et le parcours dirigeant d'Isaxio Lab", s["promesse"], corps)

    # /pro/ (brief refonte) : dirigeants et équipes, le scan offert, le mois avec ton équipe, la demi-journée, Axio
    sc = par_id["scan"]
    scan_url = CFG.get("SCAN_URL")
    secours = (f'<p class="petit-secours" data-m>{T("Ou écris-moi en privé :")} <a href="{A(ecrire(CFG, "Le scan offert"))}" data-umami-event="pro-scan-email">{CFG["EMAIL"]}</a></p>'
               if scan_url else "")
    cartes_pro = "".join(carte_offre(par_id[i], rc, FL, PRIX, CFG) for i in ("scan", "parcours-dirigeant", "atelier-equipe") if par_id[i]["statut"] == "live")
    cartes_pro = cartes_pro.replace('<article class="boite carte', '<article id="scan" class="boite carte', 1)
    corps = f'''
  <section class="page o-couv" data-bloc>
    {V.etiquette("Pour les dirigeants et les équipes")}
    <h1 class="titre" data-m>{V.surligne(typo("Tu diriges une équipe ? [Commence par 15 minutes.]"))}</h1>
    <p class="chapo" data-m>{T("Je regarde ta journée avec toi et je te montre où l'IA te ferait gagner du temps. Ensuite, tu choisis : un mois pour l'installer, une demi-journée avec ton équipe, ou Axio.")}</p>
    <div class="actions" data-m>{bouton_carte(sc, rc, FL, PRIX, CFG, "pro-haut")}</div>
    {secours}
    <p class="preuve o-preuve" data-m>{T(V.PREUVE_COURTE)}</p>
  </section>
  <section class="page bloc" id="offres-pro" data-bloc>
    {V.etiquette("Les formules pour les pros")}
    <h2 class="t2" data-m>{V.surligne(typo("Le scan est offert, [le reste sur devis]"))}</h2>
    <p class="chapo" data-m style="margin-top:18px">{T("Chaque entreprise est différente. Après le scan, je te propose ce qui colle à ton équipe, avec un prix clair.")}</p>
    <div class="cartes" style="margin-top:clamp(22px,3vw,36px)">{cartes_pro}</div>
    <p class="r-toutes" data-m style="margin-top:18px"><a href="{rc}dirigeants/">Le détail du mois avec ton équipe</a> · <a href="{rc}equipes/">Le détail de la demi-journée</a></p>
  </section>
{KT.bloc_metiers(sys.modules[__name__], rc, FL, "pro").lstrip()}
  <section class="page bloc" id="axio" data-bloc>
    {V.etiquette("Axio")}
    <div class="encart-pro" data-m><p>{T("Axio, des assistants IA pour les petites entreprises")}<small>{T("Quand tu veux passer à l'action : des assistants qui s'occupent des tâches qui reviennent, comme les mails, les devis, les relances ou les rendez-vous.")}</small></p><a class="btn clair" href="https://axio-assistant.com/" data-umami-event="pro-axio">{T("Découvrir Axio")} {FL}</a></div>
  </section>''' + V.cloture("Commence par [15 minutes].", T("Le scan est offert, en visio. Tu repars avec deux ou trois idées concrètes pour ta semaine."),
                           bouton_carte(sc, rc, FL, PRIX, CFG, "pro-bas"), ident="reserver", plus=secours)
    ecris("/pro/", "Pour les dirigeants et les équipes · Isaxio Lab", "Le scan IA offert de 15 minutes, un mois pour installer l'IA dans ton équipe, une demi-journée d'atelier, et Axio.", corps,
          css=".petit-secours{margin-top:12px;font-size:15px;font-weight:600}.petit-secours a{color:inherit}")

    # pages par thème, pour les posts et les reels : le problème, le réflexe, la ressource contre l'email, le cours
    for th in THEMES:
        o = par_id[th["ressource"]]
        corps = f'''
  <section class="page o-couv" data-bloc>
    {V.etiquette(th["etiquette"])}
    <h1 class="titre" data-m>{V.surligne(typo(th["titre"]))}</h1>
    <p class="chapo" data-m>{T(th["probleme"])}</p>
    <div class="boite reflexe" data-m><p class="rub">Le réflexe à retenir</p><p class="phrase">{T(th["reflexe"])}</p></div>
  </section>
  <section class="page bloc" data-bloc><div class="pile">{fiche_checklist(o, rc, FL, CFG, ident="checklist")}</div></section>''' + \
            V.cloture("Va plus loin en [une heure].", T("Le cours du mercredi midi : en visio, en petit groupe, sans jargon. Tu repars en sachant t'en servir seul."),
                      CTA_COURS(rc, "theme-" + th["chemin"].strip("/")), ident="cours")
        ecris(th["chemin"], th["titre_page"], typo(th["probleme"]), corps,
              css=".reflexe{margin-top:clamp(22px,3vw,34px);padding:clamp(18px,2.4vw,28px);max-width:44em}.reflexe .phrase{margin-top:8px;font-weight:800;font-stretch:88%;font-size:clamp(22px,2.4vw,30px);line-height:1.15}")

    # /confidentialite/ : la politique de confidentialité est la partie « Données personnelles » des mentions légales
    redirection(R, "/confidentialite/", "/ia-au-quotidien/mentions-legales/#donnees")

    # /cohorte/ et /soiree/ : construites, non liées
    redirection(R, "/cohorte/", "/programme/")   # l'ancien brouillon « 4 semaines » est remplacé par le programme
    for ident, titre in (("soiree", "La soirée « L'IA sans peur » · Isaxio Lab"),):
        o = par_id[ident]
        ecris(o["page"], titre, o["promesse"], couverture(o, **kw) + corps_offre(o, num=(ident == "soiree"), **kw))

    # /gratuit/
    blocs = bloc_lien(par_id["quiz"], rc, FL, "Diagnostic · 2 minutes")
    for i in ("checklist-donnees", "checklist-voix", "checklist-jouet"):
        blocs += fiche_checklist(par_id[i], rc, FL, CFG)
    blocs += f'<div data-bloc>{KT.lien_kit(sys.modules[__name__], rc, FL, "papiers", "gratuit", "Envie d un kit complet ?".replace("d un", "d" + chr(39) + "un"))}</div>'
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
          "Un diagnostic en deux minutes et trois checklists à garder sous la main. Gratuit, contre ton prénom et ton email.", f'''
  <section class="page o-couv" data-bloc>
    <p class="o-fil" data-m>Gratuit</p>
    <h1 class="titre" data-m>Pour commencer, sans rien payer</h1>
    <p class="chapo" data-m>Des ressources courtes, utiles tout de suite. Prends ce qui te sert.</p>
    <div class="actions" data-m>{CTA_COURS(rc, "gratuit")}</div>
  </section>
  <section class="page bloc"><div class="pile">{blocs}
  </div></section>''' + bloc_quiz(rc, FL))

    # /regles/ et /manifeste/ : le manifeste a quitté le site (22/12/2026), les anciennes adresses renvoient vers l'accueil
    for chemin in ("/regles/", "/manifeste/"):
        redirection(R, chemin)

    # /quiz/
    live = {x["id"] for x in offres if x["statut"] == "live"}
    profils, utiles = {}, []
    for lettre, p in QUIZ["profils"].items():
        off = {c: [i for i in ids if i in live] for c, ids in p["offres"].items()}
        for ids in off.values():
            utiles += [i for i in ids if i not in utiles]
        profils[lettre] = {"cle": p["cle"], "nom": p["nom"], "texte": typo(p["texte"]), "ct": typo(p["conseils_titre"]),
                           "conseils": [typo(c) for c in p["conseils"]], "action": typo(p["action"]), "offres": off,
                           "reflexe": next({"nom": typo(x["nom"]), "t": typo(x["t"])} for x in V.METHODE["reflexes"] if x["id"] == p["reflexe"])}
    donnees = {"questions": [{"q": typo(q["q"]), "r": [[typo(t), v] for t, v in q["r"]]} for q in QUIZ["questions"]],
               "profils": profils, "accroches": {i: par_id[i].get("accroche_quiz") for i in utiles if par_id[i].get("accroche_quiz")}}
    for i, a in donnees["accroches"].items():
        donnees["accroches"][i] = typo(a) if isinstance(a, str) else {k: typo(v) for k, v in a.items()}
    gabarits = "".join(f'<template id="o-{i}">{carte_offre(par_id[i], rc, FL, PRIX, CFG, quiz=True)}</template>' for i in utiles)
    moi = sys.modules[__name__]   # un kit suggéré sous l'offre principale, selon le profil
    phrases = {"I": ("devoirs", "Pour cadrer l'IA à la maison, à ton rythme :"), "C": ("papiers", "Pour t'entraîner entre-temps, sur tes vrais papiers :"),
               "D": ("papiers", "Pour gagner du temps dès ce soir :"), "A": ("budget", "Pour un usage auquel tu n'as pas pensé :")}
    gabarits += "".join(f'<template id="k-{l}">{KT.lien_kit(moi, rc, FL, i, "quiz", t)}</template>' for l, (i, t) in phrases.items())
    gabarits += f'<template id="k-pro">{KT.lien_vote(moi, rc, FL, "quiz", "Pas prêt pour un appel ? On prépare des kits par métier.", "Artisans, coachs, agents immobiliers.")}</template>'
    form = formulaire(CFG, rc, FL, "quiz", "Voir mon profil", "Merci {prenom}. Ton profil s'affiche, et ta fiche arrive par email.",
                      sans="Je te l'envoie en message privé.", caches=("profil", "couloir"))
    secret = "Tes réponses restent dans ton navigateur. Seuls ton profil et ton couloir partent avec ton prénom et ton email." \
        if CFG.get("FORM_ENDPOINT") else "Tes réponses ne quittent pas ton navigateur."
    css_q = open(R + "/_sources/quiz.css", encoding="utf-8").read()
    ecris("/quiz/", "Quel est ton profil face à l'IA ? · le diagnostic gratuit d'Isaxio Lab", par_id["quiz"]["promesse"], f'''
  <section class="page o-couv quiz" id="quiz">
    <h1 class="vh">Diagnostic IA gratuit : {T(QUIZ["titre"])}</h1>
    <div id="q-intro">
      <p class="etq">Diagnostic gratuit · 8 questions · 2 minutes</p>
      <p class="titre" aria-hidden="true">Quel est ton profil <mark class="sl">face à l'IA</mark>{NBSP}?</p>
      <p class="chapo">Ton profil, trois conseils pour commencer et ta première action pour cette semaine. À la fin, tu laisses ton prénom et ton email, et ton résultat s'affiche.</p>
      <div class="boite q-reco">
        <p class="r-h" style="margin-top:0">Tu te reconnais si…</p>
        <ul class="o-liste"><li>Tout le monde en parle et tu ne sais pas par où commencer.</li><li>Tu as essayé ChatGPT une fois, et tu as laissé tomber.</li><li>Tu t'en sers déjà, mais tu ne sais pas toujours si tu peux lui faire confiance.</li></ul>
      </div>
      <div class="actions"><button class="btn rouge" type="button" id="q-go" data-umami-event="quiz-commencer">Je commence le diagnostic {FL}</button></div>
      <p class="note" style="margin-top:18px">Tes réponses ne quittent pas ton navigateur.</p>
      <noscript><p class="chapo" style="margin-top:18px">Ce diagnostic a besoin de JavaScript. Sans lui, va voir <a href="{rc}gratuit/">les ressources gratuites</a>.</p></noscript>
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
    <div id="q-porte" hidden>
      <p class="o-fil">C'est fini</p>
      <h2 class="titre" tabindex="-1" id="q-porte-t">Ton profil est <mark class="sl">prêt</mark></h2>
      <p class="chapo">Laisse ton prénom et ton email : ton profil s'affiche tout de suite, et je t'envoie ta fiche en PDF.</p>
      <div class="boite r-boite q-porte-f">{form}
        <p class="note" style="margin-top:12px">{T(secret)}</p></div>
    </div>
    <div id="q-res" hidden>
      <p class="o-fil">Ton profil</p>
      <h2 class="titre" id="r-nom" tabindex="-1"></h2>
      <p class="chapo" id="r-texte"></p>
      <div class="r-grille">
        <div>
          <h3 class="r-h">{T("Le réflexe à travailler en premier")}</h3>
          <div class="r-reflexe"><b id="r-reflexe"></b><p id="r-reflexe-t"></p></div>
          <h3 class="r-h" id="r-ct"></h3>
          <ol class="o-pas num" id="r-conseils"></ol>
          <h3 class="r-h">Ta première action cette semaine</h3>
          <p class="q-action"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg><span id="r-action"></span></p>
        </div>
        <div>
          <h3 class="r-h">{T("Ta prochaine étape")}</h3>
          <div id="r-offre"></div>
          <div id="r-kit"></div>
          <p class="r-toutes"><a href="{rc}#formules" data-umami-event="quiz-toutes-formules">Voir toutes les formules</a></p>
        </div>
      </div>
      <div class="boite r-boite r-lettre">
        <div>
          <p class="o-fil">Pour continuer chaque semaine</p>
          <h3 class="r-h" style="margin-top:6px">{T("La lettre du jeudi")}</h3>
          <p>{T("Chaque jeudi à 8 h, je prends une grande question sur l'IA, celle qu'on entend au dîner ou au bureau, et je la démêle avec toi. Des faits vérifiés, un réflexe à tester le soir même et mon avis franc.")}</p>
          <p class="note">{T("Gratuit, par email, sur Substack. Tu te désinscris en un clic.")}</p>
        </div>
        <a class="btn" href="https://isaxiolab.substack.com/subscribe?utm_source=lab&amp;utm_medium=quiz" target="_blank" rel="noopener" data-umami-event="quiz-substack">{T("Je reçois la lettre du jeudi")} {FL}</a>
      </div>
      <div class="r-bas">
        <div class="boite r-boite">
          <h3 class="r-h" style="margin-top:0">Ta fiche <span id="r-fiche-nom"></span></h3>
          <p class="r-dl-fiche">{T("Elle arrive dans ta boîte mail.")} <a id="r-fiche" href="{rc}media/ressources/fiche-profil-curieux.pdf" download data-umami-event="quiz-fiche">Ou télécharge-la tout de suite (PDF)</a></p>
        </div>
        <div class="boite r-boite">
          <h3 class="r-h" style="margin-top:0">Partage ton profil</h3>
          <img id="r-img" alt="" width="1080" height="1350" loading="lazy">
          <p class="r-liens"><a id="r-dl" download data-umami-event="quiz-image">Télécharger mon image</a> · <button class="lien" type="button" id="r-copie" data-umami-event="quiz-copie">Copier le lien du diagnostic</button></p>
          <p class="note" id="r-copie-ok" role="status" style="margin-top:10px"></p>
        </div>
      </div>
      <p class="r-liens"><button class="lien" type="button" id="q-refaire">Refaire le diagnostic</button> · <a href="{rc}gratuit/">Toutes les ressources gratuites</a></p>
    </div>
  </section>
  {gabarits}
  <script type="application/json" id="q-donnees">{json.dumps(donnees, ensure_ascii=False).replace("</", "<\\/")}</script>''',
          css=css_q, scripts=f'<script src="quiz.js"></script>\n')

    # /atelier/ : le rendez-vous gratuit du mois. Brouillon (lié nulle part) tant que statut = draft dans offres.json
    at = par_id["atelier-gratuit"]
    quand = (f'{date_fr(at["session"]["date"]).capitalize()} à {int(at["session"]["date"][11:13])} h' if at["session"].get("date") else "")
    form_at = formulaire(CFG, rc, FL, "atelier", "Je m'inscris" if quand else "Préviens-moi de la date",
                         "C'est noté, {prenom}. " + ("Je t'envoie le lien de la visio avant l'atelier." if quand else "Je t'écris dès que la date est fixée."), sans="Écris-moi en privé pour t'inscrire.")
    ecris("/atelier/", "L'atelier gratuit, en direct · Isaxio Lab", at["promesse"], f'''
  <section class="page o-couv" data-bloc>
    {V.etiquette(typo("Gratuit · en direct · " + str(at["session"]["duree_min"]) + " minutes"))}
    <h1 class="titre" data-m>{V.surligne(typo(at["titre_surligne"]))}</h1>
    <p class="chapo" data-m>{T(at["sous_titre"])}</p>
    <p class="phrase" data-m style="margin-top:22px">{T(quand or "La date arrive bientôt.")}</p>
    <div class="actions" data-m><a class="btn rouge" href="#inscription" data-umami-event="atelier-haut">{T("Je m'inscris" if quand else "Préviens-moi de la date")} {FL}</a></div>
  </section>''' + section("Au programme", at["format"], T(at["deroule_titre"]), deroule(at)) + V.methode(typo) +
          section("Gratuit", "", T("Garde ta place" if quand else "Sois prévenu en premier"), form_at, "inscription") + section("Tes questions", "", T("Avant de t'inscrire"), bloc_faq(at)))

    import tunnel
    pages.update(tunnel.fabrique(R, sys.modules[__name__], ecris, par_id, CFG, PRIX, FL, rc))

    # la boutique de kits et les conditions de vente (brief du 24/12/2026)
    KT.fabrique(R, sys.modules[__name__], ecris, offres, CFG, FL, SITE)

    # l'entrée « famille » (brief du 27/12/2026)
    FM.fabrique(R, sys.modules[__name__], ecris, par_id, CFG, FL)
    # adresses devinées par les visiteurs, sans page jusqu'ici (404)
    redirection(R, "/mentions-legales/", "/ia-au-quotidien/mentions-legales/")
    redirection(R, "/lettre/", "https://isaxiolab.substack.com/")
    redirection(R, "/merci/", "/")
    redirection(R, "/kits/devoirs-et-enfants/", "/kits/devoirs-et-revisions/")   # nom unique du kit (Renaud, 27/12/2026)

    # plan du site : seulement les pages publiées (live et waitlist)
    publiees = ["/", "/kits/"] + [k["page"] for k in KT.D["kits"]] + ["/pro/", "/famille/"] + (["/famille/cycle/", "/famille/webinaire/"] if FM.D["pages_ouvertes"] else []) + [th["chemin"] for th in THEMES]
    for x in offres:
        p = x.get("page", "").split("#")[0]
        if p and x["statut"] in ("live", "waitlist") and p not in publiees and not p.startswith("/merci/"):
            publiees.append(p)
    publiees.append("/cgv/")
    plan = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
        "".join(f"  <url><loc>{SITE}{p}</loc></url>\n" for p in publiees) + "</urlset>\n"
    open(R + "/sitemap.xml", "w", encoding="utf-8").write(plan)
    open(R + "/robots.txt", "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    indexe(R, publiees)
    return pages, publiees
