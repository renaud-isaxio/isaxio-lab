#!/usr/bin/env python3
"""Le tunnel de vente (brief « formules et tunnel » du 22/12/2026) : /programme/, /cercle/ (liste d'attente), pages merci après paiement.
Appelé par catalogue.fabrique. Les pages merci sont noindex (comme tout le site) et hors du plan du site.
Rien ici ne crée ni ne modifie un paiement : les boutons paient seulement quand lien_stripe est rempli dans offres.json."""
import datetime as dt, json, os
import vente as V


def ics(R, K, o):
    """Fichier agenda des 4 lives, seulement quand Renaud a validé les dates (session.dates_validees)."""
    se = o["session"]
    if not se.get("dates_validees"):
        return None
    ev = []
    for k, d in enumerate(se["lives"], 1):
        debut = dt.datetime.fromisoformat(d)
        fin = debut + dt.timedelta(minutes=se["duree_min"])
        f = lambda x: x.strftime("%Y%m%dT%H%M%S")
        ev.append("BEGIN:VEVENT\r\nUID:programme-{0}-live{1}@lab.isaxio.com\r\nDTSTAMP:{2}Z\r\nDTSTART;TZID=Europe/Paris:{3}\r\nDTEND;TZID=Europe/Paris:{4}\r\n"
                  "SUMMARY:Isaxio Lab · Programme « Prends l'IA en main » · live {1}/4\r\nDESCRIPTION:Le lien du live est dans ton email de bienvenue.\r\nEND:VEVENT\r\n"
                  .format(se["lives"][0][:7], k, dt.datetime.utcnow().strftime("%Y%m%dT%H%M%S"), f(debut), f(fin)))
    doc = "BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Isaxio Lab//Programme//FR\r\nCALSCALE:GREGORIAN\r\n" + "".join(ev) + "END:VCALENDAR\r\n"
    nom = "programme-" + se["lives"][0][:7] + ".ics"
    os.makedirs(R + "/programme", exist_ok=True)
    open(R + "/programme/" + nom, "w", encoding="utf-8", newline="").write(doc)
    return nom


def liste_dates(K, o):
    se = o["session"]
    lis = "".join(f'<li data-m><span>Live {k}</span><div><b>{K.T(K.date_fr(d).capitalize())}</b>, {int(d[11:13])}{K.NBSP}h, {se["duree_min"]}{K.NBSP}minutes</div></li>'
                  for k, d in enumerate(se["lives"], 1))
    return f'<ol class="o-pas">{lis}</ol>'


def infos_publiques(R, K, par_id):
    """Petit fichier lu par la fonction serveur pour ses emails : dates validées du programme, bonus encore valable, lien du passage au pack.
    Rien de privé : tout ce qu'il contient est déjà sur le site (ou vide)."""
    p, pa = par_id["programme"], par_id["passage-pack"]
    se = p["session"]
    b = K.bonus_actif(p)
    infos = {"programme": {"dates": se["lives"] if se.get("dates_validees") else [], "duree_min": se["duree_min"],
                           "bonus_fin": b["date_limite"] if b else None, "bonus_texte": b["texte"] if b else "",
                           "lien": p.get("lien_stripe", ""), "prix": p["prix"] if p.get("lien_stripe") else None},
             "passage_pack": {"lien": pa.get("lien_stripe", ""), "prix": pa["prix"]},
             "cours": {"dates": [d.isoformat() for d in K.DATES], "lien": par_id["cours-mercredi"].get("lien_stripe", ""),
                       "prix": par_id["cours-mercredi"]["prix"] if par_id["cours-mercredi"].get("lien_stripe") else None}}
    os.makedirs(R + "/programme", exist_ok=True)
    json.dump(infos, open(R + "/programme/infos.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def fabrique(R, K, ecris, par_id, CFG, PRIX, FL, rc):
    T, A, typo = K.T, K.A, K.typo
    kw = dict(racine=rc, FL=FL, PRIX=PRIX, CFG=CFG)
    infos_publiques(R, K, par_id)

    # ───────── /programme/
    o = par_id["programme"]
    question = f'<a class="btn clair" href="{A(K.ecrire(CFG, "Le programme 4 semaines"))}" data-umami-event="programme-question">{T("Une question ? Écris-moi")}</a>'
    dates = ""
    if o["session"].get("dates_validees"):
        fin = o["session"].get("cloture")
        dates = K.section("Les dates", o["session"]["nom"], V.surligne(typo("Les 4 lives de [février]")),
                          liste_dates(K, o) + (f'<p class="o-avant" data-m style="margin-top:16px">{T("Inscriptions closes le " + K.date_fr(fin) + " ou à " + str(o["places"]) + " inscrits.")}</p>' if fin else ""))
    lis = "".join(f"<li data-m>{T(x)}</li>" for x in o["recois"])
    recois = K.section("En pratique", "", "Tout ce que tu reçois",
                       f'<ul class="recois-l">{lis}</ul>' + K.bloc_bonus(o, "bonus-c grand") + K.bloc_places(o, CFG) + K.bloc_garantie(o, CFG) +
                       f'<div class="milieu" data-m>{K.bouton(o, **kw)}</div>')
    apres = f'''
  <section class="page bloc" data-bloc>
    {K.entete("Et après ?", "")}
    <div class="o-2col">
      <div><h2 class="t3" data-m>{V.surligne("Et après les [4 semaines] ?")}</h2></div>
      <div><p class="o-avant" data-m style="margin:0 0 18px">{T("Tu pourras rejoindre le Cercle Isaxio, le rendez-vous mensuel pour rester à jour, au prix membre fondateur.")}</p>
      <a class="lien-fort" data-m href="{rc}cercle/" data-umami-event="programme-cercle">{T("Découvrir le Cercle")} {FL}</a></div>
    </div>
  </section>'''
    corps = (K.couverture(o, **kw, second=question, preuve=o["preuve"]) + V.methode(typo) + K.bloc_sauras(o)
             + K.section(o["deroule_rub"], o["format"], T(o["deroule_titre"]), K.deroule(o, num=False)) + dates + recois
             + f'''
  <section class="page bloc" data-bloc>
    {K.entete("Pour qui", "")}
    {K.bloc_qui(o)}
  </section>''' + f'''
  <section class="page bloc" data-bloc>
    {K.entete("Tes questions", "")}
    <h2 class="t3" data-m style="margin-bottom:clamp(20px,3vw,36px)">Avant de te lancer</h2>
    {K.bloc_faq(o)}
  </section>''' + apres
             + V.cloture("Dans 4 semaines, [tu t'en serviras tous les jours].", T(o["phrase_carte"]), "", ident="reserver",
                         plus=K.bloc_prix(o, rc, FL, PRIX, CFG) + K.bloc_garantie(o, CFG))
             + V.barre_mobile(T(o["nom_carte"]) + (f" · {T(K.prix_texte(o))}" if K.prix_texte(o) else ""), "#reserver", "Réserver" if K.prix_texte(o) else "On en parle", "programme-barre")
             + K.bloc_quiz(rc, FL))
    ecris("/programme/", "Programme « Prends l'IA en main » · 4 semaines en petit groupe · Isaxio Lab", o["sous_titre"].replace("« ", "").replace(" »", ""), corps)

    # ───────── /cercle/ (liste d'attente des membres fondateurs)
    c = par_id["cercle"]
    cartes = ""
    for fo in c["formules"]:
        pour = f'<p class="rub">{T(fo["pour"])}</p>' if fo["pour"] else '<p class="rub">Pour tous</p>'
        cartes += (f'<article class="boite carte{" avant" if fo["id"] == "pro" else ""}" data-m><div class="haut-c"><span class="badge">{T(fo["nom"])}</span>'
                   f'<span class="prix-p">{T(fo["prix"])}</span></div>{pour}<h3>{T("Le Cercle " + fo["nom"])}</h3>'
                   f'<p class="tr">Ce que tu reçois</p><ul class="coches">{"".join(f"<li>{T(x)}</li>" for x in fo["recois"])}</ul></article>')
    fondateurs = (f'<p class="places" data-m>{T("Les 10 premiers membres gardent leur prix à vie, tant qu" + chr(39) + "ils restent abonnés.")}</p>'
                  if CFG.get("CERCLE_PRIX_A_VIE") else "")
    form = K.formulaire(CFG, rc, FL, "cercle", "Je rejoins la liste des fondateurs", "C'est noté. Tu seras parmi les premiers prévenus à l'ouverture.", sans="Écris-moi en privé pour être prévenu.",
                        choix={"nom": "formule", "legende": "La formule qui t'intéresse", "options": [("essentiel", "Essentiel"), ("pro", "Pro (dirigeants, indépendants)")]})
    corps = f'''
  <section class="page o-couv" data-bloc>
    {V.etiquette("Bientôt · liste des membres fondateurs")}
    <h1 class="titre" data-m>{V.surligne(typo("Le Cercle Isaxio, [pour ne plus jamais être largué]."))}</h1>
    <p class="chapo" data-m>{T(c["promesse"])}</p>
    <div class="actions" data-m><a class="btn rouge" href="#liste" data-umami-event="cercle-haut">Je rejoins la liste des fondateurs {FL}</a></div>
  </section>
  <section class="page bloc" data-bloc>
    {K.entete("Les deux formules", "Prix membre fondateur")}
    <h2 class="vh">Les deux formules</h2>
    <div class="cartes c2">{cartes}</div>
    {fondateurs}
  </section>''' + K.section("La liste des fondateurs", "Aucun paiement aujourd'hui", T("Sois parmi les premiers prévenus"), form, "liste")
    ecris("/cercle/", "Le Cercle Isaxio · liste des membres fondateurs · Isaxio Lab", c["promesse"], corps)

    # ───────── pages merci (après un paiement Stripe), une seule étape suivante chacune
    rm = "../../"   # les pages merci sont à deux niveaux
    def merci(chemin, titre, phrase, suite="", acces=""):
        ecris(chemin, titre.replace("[", "").replace("]", "").rstrip(". ") + " · " + {"cours": "ton cours", "coaching": "ton coaching", "programme": "4 semaines", "cadeau": "ta carte cadeau"}[chemin.strip("/").split("/")[-1]] + " · Isaxio Lab", phrase, f'''
  <section class="page o-couv merci-p" data-bloc>
    {V.etiquette("Merci")}
    <h1 class="titre" data-m>{V.surligne(typo(titre))}</h1>
    <p class="chapo" data-m>{T(phrase)}</p>{acces}
  </section>{suite}''')

    p = par_id["programme"]
    bonus = K.bloc_bonus(p, "bonus-c grand")
    meet = CFG.get("LIEN_MEET", "")
    acces = (f'<p class="chapo" data-m style="margin-top:14px">{T("Ton lien Google Meet, à garder :")} <a class="lien-fort" href="{A(meet)}" target="_blank" rel="noopener" data-umami-event="merci-cours-meet">{meet.replace("https://", "")}</a></p>' if meet else "")
    def apres(etapes):   # « Ce qui se passe maintenant » (brief refonte, point 2)
        return K.section("La suite", "", T("Ce qui se passe maintenant"), K.deroule({"deroule": [{"duree": d, "t": t} for d, t in etapes]}))
    merci("/merci/cours/", "C'est [réservé].", "Le lien Google Meet est aussi dans ton email.", apres([
        ("Tout de suite", "Tu reçois ton email de confirmation avec le lien Google Meet."),
        ("La veille", "Je t'envoie un rappel à 18 h, avec le même lien."),
        ("Mercredi midi", "Ouvre le lien cinq minutes avant 12 h, sur ton ordinateur ou ton téléphone. Le cours dure une heure."),
        ("D'ici là", "Note une question que tu veux poser. J'y réponds en direct.")]) + f'''
  <section class="page bloc" data-bloc>
    <div class="boite suite-m" data-m>
      {V.etiquette("Et si tu allais plus loin ?")}
      <h2 class="t3">{T(p["titre_carte"])}</h2>
      <p class="o-avant" style="margin:12px 0 0">{T(p["phrase_carte"])}</p>
      {bonus}
      <div class="actions"><a class="btn rouge" href="{rm}programme/" data-umami-event="merci-cours-programme">Voir le programme {FL}</a></div>
    </div>
  </section>''', acces=acces)

    nom_ics = ics(R, K, p)
    if nom_ics:
        bloc_dates = liste_dates(K, p) + f'<div class="actions" data-m><a class="btn rouge" href="{rm}programme/{nom_ics}" download data-umami-event="merci-programme-agenda">Ajouter à mon agenda {FL}</a></div>'
    else:
        bloc_dates = f'<p class="o-avant" data-m>{T("Les dates des 4 lives sont dans ton email de bienvenue.")}</p>'
    merci("/merci/programme/", "Bienvenue dans [le programme].", "Le lien du groupe privé et le questionnaire de départ arrivent par email.", f'''
  <section class="page bloc" data-bloc>
    {K.entete("Tes 4 lives", p["session"]["nom"])}
    {bloc_dates}
    <p class="note" data-m style="margin-top:22px"><a href="{rm}cercle/" data-umami-event="merci-programme-cercle">{T("Et après les 4 semaines ? Le Cercle Isaxio")}</a></p>
  </section>''')

    pa = par_id["passage-pack"]
    suite_c = ""
    if pa.get("lien_stripe"):
        suite_c = f'''
  <section class="page bloc" data-bloc>
    <div class="boite suite-m" data-m>
      {V.etiquette("Envie d'un vrai suivi ?")}
      <h2 class="t3">{T("Passe au pack 3 coachings pour " + str(pa["prix"]) + " € de plus")}</h2>
      <p class="o-avant" style="margin:12px 0 0">{T("Deux coachings de plus, espacés comme tu veux. J'installe, tu essaies, j'ajuste.")}</p>
      <div class="actions"><a class="btn rouge" href="{A(pa["lien_stripe"])}" data-umami-event="merci-coaching-pack">{T(pa["cta_paiement"]["label"] + " · " + str(pa["prix"]) + " €")} {FL}</a></div>
    </div>
  </section>'''
    merci("/merci/coaching/", "C'est [réservé].", "Tu reçois le questionnaire de préparation par email. Trois questions, cinq minutes.", apres([
        ("Tout de suite", "Ton email de confirmation arrive, avec le questionnaire de préparation."),
        ("Sous 24 h", "Je t'écris pour fixer l'heure avec toi."),
        ("Le jour J", "Une heure en visio, sur tes vrais outils. J'installe trois usages avec toi."),
        ("Après", "Ta fiche perso arrive sous 24 h. Tu as 7 jours pour me poser tes questions par email.")]) + suite_c)
    merci("/merci/cadeau/", "[Merci] !", "Renaud t'envoie la carte sous 24 h, par email. Tu pourras l'imprimer ou la transférer.")
    return {}
