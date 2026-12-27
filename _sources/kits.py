"""La boutique de kits de lab.isaxio.com (brief du 24/12/2026) : /kits/, une page par kit, /kits/merci/, /kits/retrouver/, /kits/fiche-offerte/, /cgv/.
Données de vente : _content/kits.json. Fiches lues gratuitement : _content/kits-fiches-offertes.json (fabriquées par 07 - Coaching/10 - Kits/sources/fabrique.py).
Le contenu payant n'est jamais lu ici : il est servi par la fonction serveur (_serveur/espace.js)."""
import datetime as dt, json
import vente as V

NB = " "
D, FICHES = {}, {}
LAB_LETTRE = "https://isaxiolab.substack.com/subscribe?utm_source=lab&amp;utm_medium="


def charge(R):
    D.clear(); FICHES.clear()
    D.update(json.load(open(R + "/_content/kits.json", encoding="utf-8")))
    FICHES.update(json.load(open(R + "/_content/kits-fiches-offertes.json", encoding="utf-8")))
    for k in D["kits"]:   # fin d'un prix de lancement : le lien suivant prend le relais à la première fabrication après la date
        l = k.get("lancement")
        if l and l.get("lien_ensuite") and dt.date.today().isoformat() > l["fin"]:
            k["prix"], k["lien_stripe"] = l["puis"], l["lien_ensuite"]
    for k in D["kits"]:   # un kit au modèle « 3 réflexes » a son propre fichier public : sommaire par catégorie et fiches offertes
        if k.get("fiches"):
            k["public"] = json.load(open(R + "/_content/" + k["fiches"], encoding="utf-8"))
            SOMMAIRES[k["id"]] = [t for c in k["public"]["sommaire"] for t in c["fiches"]]


def kit(i):
    return next(k for k in D["kits"] if k["id"] == i)


def mini():
    return min(k["prix"] for k in D["kits"] if k["prix"])


def maxi():
    return max(k["prix"] for k in D["kits"] if k["prix"])


def prix(x):
    """Le prix affiché. Pas encore décidé : le repère reste visible, et controles.py bloque la mise en ligne."""
    return str(x["prix"]) if x["prix"] else "{{PRIX}}"


def lancement_actif(x):
    """Prix de lancement réel : {"fin": dernier jour, "puis": prix ensuite}. Passé la date, controles.py exige le nouveau prix."""
    l = x.get("lancement")
    return l if l and dt.date.today().isoformat() <= l["fin"] else None


def lancement(K, x, cls="lancement"):
    """La phrase du prix de lancement. Le navigateur la retire aussi tout seul après la date (data-fin)."""
    l = lancement_actif(x)
    return f'<span class="{cls}" data-fin="{l["fin"]}">{K.T(f"Prix de lancement jusqu'au {K.date_fr(l['fin'])}, puis {l['puis']} €")}</span>' if l else ""


def du_pack():
    return [k for k in D["kits"] if not k.get("hors_pack")]


def manquants():
    """Ce qui empêche d'ouvrir la vente (lu par controles.py)."""
    return [x["nom"] for x in D["kits"] + [D["pack"]] if not x["lien_stripe"]]


def sans_prix():
    return [x["nom"] for x in D["kits"] if not x["prix"]]


def lien_kit(K, rc, FL, ident, evt, texte):
    """Bloc court qui mène à un kit, posé après une checklist gratuite."""
    k = kit(ident)
    return (f'<div class="kit-suite"><p>{K.T(texte)}<small>{K.T(k["nom"])} · {k["prix"]}{NB}€</small></p>'
            f'<a class="btn clair" href="{rc}{k["page"].lstrip("/")}" data-umami-event="{evt}-kit-{ident}">Voir le kit {FL}</a></div>')


def lien_vote(K, rc, FL, evt, texte, petit):
    return (f'<div class="kit-suite"><p>{K.T(texte)}<small>{K.T(petit)}</small></p>'
            f'<a class="btn clair" href="{rc}kits/#attente" data-umami-event="{evt}-kits-vote">Je vote {FL}</a></div>')


def bloc_achat(K, x, evt):
    """Prix, deux cases obligatoires (art. L221-28, 13°), une case facultative pour les conseils, puis Stripe.
    Sans lien Stripe : un bouton inactif, clairement marqué, que controles.py refuse de laisser partir en ligne."""
    T = K.T
    if x["lien_stripe"] and x["prix"]:
        btn = (f'<a class="btn rouge" href="{K.A(x["lien_stripe"])}" data-achat data-kit-achat="{x["id"]}" data-prix="{x["prix"]}" aria-disabled="true" tabindex="-1">'
               f'{T("Je le prends · " + str(x["prix"]) + "\u00a0€")} {K.FLECHE}</a>')
    else:
        btn = f'<span class="btn rouge inactif" role="note" data-lien-manquant="{x["id"]}">Achat pas encore ouvert</span><!-- LIEN STRIPE À CRÉER APRÈS VALIDATION DU PRIX -->'
    cases = "".join(f'<label class="coche"><input type="checkbox" data-case> <span>{T(c)}</span></label>' for c in D["retractation"])
    return f'''<div class="boite o-prix achat" data-m data-retract>
        <span class="gros">{prix(x)}{NB}€<small>TTC, une seule fois{lancement(K, x)}</small></span>
        <div class="achat-d"><fieldset class="cases"><legend class="vh">Avant le paiement</legend>{cases}
        <label class="coche"><input type="checkbox" data-conseils> <span>{T(D["conseils"])}</span></label></fieldset>{btn}
        <p class="note" data-retract-aide>Coche les deux premières cases pour continuer. Paiement par Stripe, on ne voit jamais ta carte.</p></div>
      </div>'''


def rendre_fiche(K, f, evt, h="h3"):
    T, A = K.T, K.A
    verif = "".join(f"<li>{T(v)}</li>" for v in f["verif"])
    return f'''<article class="boite fiche-k" data-apercu="{evt}" data-m>
      <p class="rub">Fiche {f["numero"]} · offerte</p>
      <{h}>{T(f["t"])}</{h}>
      <p class="intro">{T(f["situation"])}</p>
      <div class="fk-2"><p><b>Ce que tu donnes à l'IA</b>{T(f["donne"])}</p><p><b>Ce que tu masques</b>{T(f["masque"])}</p></div>
      <p class="fk-t">Le prompt à copier</p>
      <pre class="prompt" id="prompt-{evt}" tabindex="0">{K.H.escape(f["prompt"], quote=False)}</pre>
      <button class="btn" type="button" data-copie="prompt-{evt}">Copier le prompt</button>
      <p class="fk-t">Exemple inventé</p>
      <div class="fk-2"><p><b>Avant</b>{T(f["avant"])}</p><p><b>Après</b>{T(f["apres"])}</p></div>
      <p class="fk-t">La relance utile</p><p>{T("« " + f["relance"] + " »")}</p>
      <p class="fk-t">Ce que tu vérifies</p><ul class="o-liste">{verif}</ul>
      <p class="fk-piege"><b>Le piège à éviter.</b> {T(f["piege"])}</p>
    </article>'''


def rendre_tache(K, f, evt):
    """Une fiche offerte du kit « 50 tâches » : même composant, avec les titres des 3 réflexes."""
    T = K.T
    blocs = "".join((f"<p>{T(b['avant'])}</p>" if b["avant"] else "") + f'''<pre class="prompt" id="prompt-{evt}-{f["n"]}-{i}" tabindex="0">{K.H.escape(b["prompt"], quote=False)}</pre>
      <button class="btn" type="button" data-copie="prompt-{evt}-{f["n"]}-{i}">Copier le prompt</button>''' for i, b in enumerate(f["demander"], 1))
    return f'''<article class="boite fiche-k" id="fiche-{f["n"]}" data-apercu="{evt}" data-m>
      <p class="rub">Fiche {f["n"]} · offerte</p>
      <h3>{T(f["t"])}</h3>
      <p class="intro">{T(f["accroche"])}</p>
      <div class="fk-2"><p><b>{T("Temps gagné :")}</b>{T(f["gain"])}</p><p><b>{T("Ce que tu donnes à l'IA :")}</b>{T(f["donne"])}</p></div>
      <p class="fk-t">Demander</p>
      {blocs}
      <p class="fk-t">{T("Vérifier :")}</p><p>{T(f["verifier"])}</p>
      <p class="fk-piege"><b>{T("Protéger :")}</b> {T(f["proteger"])}</p>
    </article>'''


def carte_kit(K, k, rc, FL, evt):
    T = K.T
    return f'''<article class="boite carte" data-gamme="vie" data-m>
          <div class="haut-c"><span class="badge">{k["nb"]} fiches</span><span class="prix-p">{prix(k)}{NB}€<span class="vh"> TTC</span></span></div>
          <h3><a href="{rc}{k["page"].lstrip("/")}">{T(k["nom"])}</a></h3>
          <p class="pro">{T(k["carte"])}</p>
          <div class="bas"><a class="btn" href="{rc}{k["page"].lstrip("/")}" data-umami-event="{evt}-kit-{k["id"]}" aria-label="{K.A("Voir le kit " + k["court"])}">Voir le kit {FL}</a></div>
        </article>'''


def bloc_accueil(K, FL):
    """Accueil : la première marche payante, juste avant le cours."""
    p = D["pack"]
    vedette = "".join(f'<div class="encart-k" data-m><p>{K.T(k["nom"])}<small>{K.T(k["sous_titre"])}</small></p><a class="btn" href="{k["page"].lstrip("/")}" data-umami-event="accueil-kit-{k["id"]}">{K.T(f"Voir le kit · {prix(k)} €")} {FL}</a></div>' for k in D["kits"] if k.get("accueil"))
    return vedette + f'''<div class="kits-acc" id="kits" data-m>
      <div><p class="rub">Pour avancer seul</p><h3>{K.T("Nos kits pratiques, dès " + str(mini()) + " €")}</h3>
      <p>{K.T("Tes papiers, les devoirs, ton budget. Des fiches avec le prompt à copier, ce que tu vérifies et le piège à éviter.")}</p></div>
      <ul>{"".join(f'<li><a href="{k["page"].lstrip("/")}" data-umami-event="accueil-kit-{k["id"]}">{K.T(k["court"])}<span>{k["prix"]}{NB}€</span></a></li>' for k in du_pack())}
      <li><a href="kits/#pack" data-umami-event="accueil-pack-kits">Les trois ensemble<span>{p["prix"]}{NB}€</span></a></li></ul>
    </div>'''


def une_accueil(K, FL):
    """Tout en haut de l'accueil : le kit mis en avant. Jamais de prix barré : aucun prix plus élevé n'a été pratiqué."""
    return "".join(f'''<section class="page" aria-label="{K.A("Le kit à la une")}"><a class="une-k" href="{k["page"].lstrip("/")}" data-umami-event="accueil-une-{k["id"]}">
      <div><p class="badge">Nouveau kit</p><h2>{K.T(k["nom"])}</h2><p class="une-t">{K.T(f"{k['nb']} fiches prêtes à l'emploi pour tes papiers, ton budget, ta famille et ton travail. Accès immédiat.")}</p></div>
      <div class="une-p"><p><b>{prix(k)}{NB}€</b><small>TTC, payé une seule fois</small></p>{lancement(K, k)}<span class="btn">Je découvre le kit {FL}</span></div>
    </a></section>''' for k in D["kits"] if k.get("accueil"))


def bloc_metiers(K, rc, FL, evt):
    ks = [k for k in D["a_venir"] if k["gamme"] == "metier"]
    cartes = "".join(f'<article class="boite carte"><p class="rub">En préparation</p><h3>{K.T(k["nom"])}</h3><ul class="kit-ex">{"".join(f"<li>{K.T(e)}</li>" for e in k["exemples"])}</ul></article>' for k in ks)
    return f'''
  <section class="page bloc" id="kits-metiers" data-bloc>
    {V.etiquette("Les kits métiers")}
    <h2 class="t2" data-m>{V.surligne(K.typo("Pas encore prêt [pour un appel] ?"))}</h2>
    <p class="chapo" data-m style="margin-top:18px">{K.T("On prépare des kits pour avancer seul, métier par métier. Dis-nous lequel tu veux en premier.")}</p>
    <div class="cartes" style="margin-top:clamp(22px,3vw,36px)">{cartes}</div>
    <div class="actions" data-m><a class="btn clair" href="{rc}kits/#attente" data-umami-event="{evt}-kits-metiers">Je vote pour le mien {FL}</a></div>
  </section>'''


def page_taches(K, k, r2, FL, faq):
    """La page du kit « 50 tâches » (FICHE-PRODUIT.md du 26/12/2026) : mêmes sections que les autres kits, quatre fiches offertes, sommaire par catégorie."""
    T, i, P = K.T, k["id"], k["public"]
    fiches = "".join(f'<div{" style=" + chr(34) + "margin-top:clamp(20px,3vw,36px)" + chr(34) if n else ""}>{rendre_tache(K, f, i)}</div>' for n, f in enumerate(P["offertes"]))
    som, n = "", 1
    for c in P["sommaire"]:
        som += f'<p class="fk-t">{T(c["cat"])}</p><ol class="sommaire-k" start="{n}">' + "".join(f"<li data-m>{T(t)}</li>" for t in c["fiches"]) + "</ol>"
        n += len(c["fiches"])
    return f'''
  <section class="page o-couv" data-bloc data-kit-vue="{i}">
    <p class="o-fil" data-m><a href="{r2}kits/">Les kits</a> · {T(k["court"])}</p>
    <h1 class="titre" data-m>{V.surligne(K.typo(k["titre"]))}</h1>
    <p class="chapo" data-m>{T(k["sous_titre"])}</p>
    <div class="actions" data-m><a class="btn rouge" href="#acheter" data-umami-event="kit-{i}-haut">{T(f"Je le prends · {prix(k)} €")} {FL}</a><a class="btn clair" href="#fiche-offerte">Lire des fiches avant</a></div>
    <p class="preuve o-preuve" data-m>{T(k["preuve"])}</p>
  </section>
  <section class="page bloc" data-bloc>
    {V.etiquette("Dès ce soir")}
    <h2 class="t2" data-m>{V.surligne("Ce que tu sauras [faire]")}</h2>
    {V.sauras([K.typo(x) for x in k["ce_soir"]])}
    <p class="chapo calcul-k" data-m>{T(k["calcul"])}</p>
  </section>
  <section class="page bloc" id="fiche-offerte" data-bloc>
    {V.etiquette("Lis avant d'acheter")}
    <h2 class="t2" data-m style="margin-bottom:clamp(20px,3vw,36px)">{V.surligne("Quatre fiches entières, [offertes]")}</h2>
    {fiches}
  </section>''' + K.section("Le contenu", f'{k["nb"]} fiches', T(f"Les {k['nb']} tâches"), f'{som}<p class="fk-t">Et aussi</p><ul class="recois-l">{"".join(f"<li data-m><span>{T(b)}</span></li>" for b in k["bonus"])}</ul>') + f'''
  <section class="page bloc" data-bloc>
    {K.entete("Pour qui", "")}
    {K.bloc_qui(dict(pour_qui=k["oui"], pas_pour_qui=k["non"]))}
  </section>''' + faq(r2, k["faq"]) + V.cloture("Commence [ce soir].", T(k["cloture"]), "", ident="acheter", plus=bloc_achat(K, k, i)) + f'''
  <section class="page bloc" data-bloc>
    <div class="encart-k" data-m><p>{T("Tu préfères pratiquer en direct avec moi ?")}<small>{T("Le cours du mercredi midi : une heure en visio, 29 €.")}</small></p><a class="btn clair" href="{r2}ia-au-quotidien/" data-umami-event="kit-{i}-cours">Voir le cours {FL}</a></div>
  </section>
  <section class="page bloc" data-bloc><h2 class="t3" data-m style="margin-bottom:clamp(20px,3vw,36px)">Les autres kits</h2><div class="cartes">''' + "".join(carte_kit(K, x, r2, FL, "kit") for x in D["kits"] if x is not k) + "</div></section>" + \
        V.barre_mobile(f'{T(k["court"])} · {prix(k)}{NB}€', "#acheter", "Je le prends", f"kit-{i}-barre").replace('aria-label="Réserver"', 'aria-label="Acheter"')


def fabrique(R, K, ecris, offres, CFG, FL, SITE):
    T, A, typo = K.T, K.A, K.typo
    pk, kits, venir = D["pack"], D["kits"], D["a_venir"]
    total = sum(k["prix"] for k in du_pack())
    rc = "../"

    def js(r):
        return f'<script src="{r}kits/kits.js"></script>\n'

    def faq(r, questions=None):
        lis = ""
        for q in questions or D["faq"]:
            rep = T(q["r"]).replace("«" + NB + "Retrouver mes kits" + NB + "»", f'<a href="{r}kits/retrouver/">Retrouver mes kits</a>').replace("cours du mercredi midi", f'<a href="{r}ia-au-quotidien/">cours du mercredi midi</a>')
            lis += f'<details data-m><summary>{T(q["q"])}</summary><p>{rep}</p></details>'
        return f'''
  <section class="page bloc" data-bloc>
    {K.entete("Tes questions", "")}
    <h2 class="t3" data-m style="margin-bottom:clamp(20px,3vw,36px)">Avant d'acheter</h2>
    <div class="faq">{lis}</div>
  </section>'''

    # ── /kits/
    bientot = lambda k: f'<article class="boite carte bientot" data-gamme="{k["gamme"]}" data-m><p class="rub">Bientôt</p><h3>{T(k["nom"])}</h3><ul class="kit-ex">{"".join(f"<li>{T(e)}</li>" for e in k["exemples"])}</ul>' + (f'<div class="bas"><a class="btn clair" href="{rc}{k["page"].lstrip("/")}" data-umami-event="boutique-bientot-{k["id"]}">Ce qu’on prépare {FL}</a></div>'.replace("’", chr(39)) if k.get("page") else "") + "</article>"
    grille = "".join(carte_kit(K, k, rc, FL, "boutique") for k in kits) + "".join(bientot(k) for k in venir)
    vote = K.formulaire(CFG, rc, FL, "kits", "Je vote pour ce kit", "Merci {prenom}. Le kit le plus demandé sort en premier, et tu seras prévenu.", sans="Écris-moi son nom en privé.", classe_btn="btn",
                        choix={"nom": "kit", "legende": "Le kit que tu veux en premier", "options": [(k["id"], k["nom"]) for k in venir]})
    ecris("/kits/", "Les kits · tes papiers, les devoirs et ton budget avec l'IA · Isaxio Lab",
          f"Des kits pratiques dès {mini()} € : des fiches avec le prompt à copier, ce que tu vérifies et le piège à éviter. Compatibles avec les versions gratuites.", f'''
  <section class="page o-couv" data-bloc>
    {V.etiquette("Les kits")}
    <h1 class="titre" data-m>{V.surligne("Des kits pour la [vraie vie]")}</h1>
    <p class="chapo" data-m>{T("Tu ouvres la fiche qui ressemble à ton problème, tu copies le prompt, tu vérifies. Cinq minutes, avec l'assistant que tu as déjà.")}</p>
    <div class="actions" data-m><a class="btn rouge" href="#pack" data-umami-event="boutique-pack-haut">{T(f"Les 3 kits pour {pk['prix']} €")} {FL}</a></div>
  </section>
  <section class="page bloc" id="tous" data-bloc>
    <h2 class="vh">Tous les kits</h2>
    <div class="filtres" role="group" aria-label="Filtrer les kits" data-filtres hidden>
      <button type="button" aria-pressed="true" data-filtre="tous">Tous</button><button type="button" aria-pressed="false" data-filtre="vie">Vie quotidienne</button><button type="button" aria-pressed="false" data-filtre="metier">{T("TPE et métiers")}</button>
    </div>
    <p class="vh" role="status" data-filtre-dit></p>
    <div class="cartes" data-grille>{grille}</div>
  </section>
  <section class="page bloc" id="pack" data-bloc>
    {V.etiquette("Le pack")}
    <div class="o-2col">
      <div><h2 class="t3" data-m>{V.surligne("Les 3 kits [ensemble]")}</h2>
      <p class="chapo" data-m>{T(pk["phrase"] + f" Séparément, ils coûtent {total} €. Tu économises {total - pk['prix']} €.")}</p></div>
      <div>{bloc_achat(K, pk, "pack")}</div>
    </div>
  </section>''' + K.section("Comment ça marche", "", T("Trois minutes, et c'est à toi"),
        '<ol class="o-pas num">' + "".join(f"<li data-m><span>{i}</span><div>{T(x)}</div></li>" for i, x in enumerate([
            "Tu paies par carte, avec Stripe.", "Tu reçois un lien personnel par email.", "Ton kit s'ouvre en ligne. Tu copies, tu imprimes, tu reviens quand tu veux."], 1)) + "</ol>"
        + f'<p class="note" data-m style="margin-top:16px">{T("Déjà acheté ?")} <a href="{rc}kits/retrouver/" data-umami-event="boutique-retrouver">Retrouver mes kits</a></p>') + faq(rc)
        + K.section("Bientôt", "Ton vote compte", T("Quel kit veux-tu ensuite ?"), vote, "attente"), scripts=js(rc))

    # ── une page par kit
    r2 = "../../"
    for k in kits:
        if k.get("public"):
            ecris(k["page"], f'{k["nom"]} · {prix(k)} € · Isaxio Lab', k["desc"], page_taches(K, k, r2, FL, faq), scripts=js(r2))
            continue
        f = FICHES[k["id"]]
        sommaire = "".join(f"<li data-m>{T(x)}</li>" for x in SOMMAIRES[k["id"]])
        bonus = ["Le mode d'emploi en 3 minutes, et ce qu'on ne colle jamais dans une IA", "La carte mémo : 5 ingrédients pour bien demander, 5 relances quand la réponse déçoit", "Le défi 7 jours, dix minutes par jour"]
        if k["id"] == "budget":
            bonus.insert(0, "Le tableur, pour Excel, Google Sheets ou Numbers")
        rattrapage = K.formulaire(CFG, r2, FL, "kits-fiche", "Je reçois la fiche gratuite", "C'est parti, {prenom}. La fiche arrive dans ta boîte mail.", sans="Pour recevoir une fiche gratuite :", classe_btn="btn")
        autres = [x for x in kits if x is not k]
        corps = f'''
  <section class="page o-couv" data-bloc data-kit-vue="{k["id"]}">
    <p class="o-fil" data-m><a href="{rc}">Les kits</a> · {T(k["court"])}</p>
    <h1 class="titre" data-m>{V.surligne(typo(k["titre"]))}</h1>
    <p class="chapo" data-m>{T(k["sous_titre"])}</p>
    <div class="actions" data-m><a class="btn rouge" href="#acheter" data-umami-event="kit-{k["id"]}-haut">{T(f"Je le prends · {k['prix']} €")} {FL}</a><a class="btn clair" href="#fiche-offerte">Lire une fiche avant</a></div>
    <p class="preuve o-preuve" data-m>{T("Accès immédiat, en ligne et imprimable. Marche avec ChatGPT, Claude, Mistral et Gemini, même gratuits.")}</p>
  </section>
  <section class="page bloc" data-bloc>
    {V.etiquette("Dès ce soir")}
    <h2 class="t2" data-m>{V.surligne("Ce que tu sauras [faire]")}</h2>
    {V.sauras([typo(x) for x in k["ce_soir"]])}
    <p class="chapo calcul-k" data-m>{T(k["calcul"])}</p>
  </section>
  <section class="page bloc" id="fiche-offerte" data-bloc>
    {V.etiquette("Lis avant d'acheter")}
    <h2 class="t2" data-m style="margin-bottom:clamp(20px,3vw,36px)">{V.surligne("Une fiche entière, [offerte]")}</h2>
    {rendre_fiche(K, f, k["id"])}
  </section>''' + K.section("Le contenu", f'{k["nb"]} fiches', T(f"Les {k['nb']} situations"), f'<ol class="sommaire-k">{sommaire}</ol><p class="fk-t">Et aussi</p><ul class="recois-l">{"".join(f"<li data-m>{T(b)}</li>" for b in bonus)}</ul>') + f'''
  <section class="page bloc" data-bloc>
    {K.entete("Pour qui", "")}
    {K.bloc_qui(dict(pour_qui=k["oui"], pas_pour_qui=k["non"]))}
  </section>''' + faq(r2) + V.cloture("Commence [ce soir].", T("Tu ouvres la fiche 1, tu copies, tu vérifies. Cinq minutes suffisent."), "", ident="acheter",
            plus=bloc_achat(K, k, k["id"]) + f'<div class="o-suite" data-m><a class="btn clair" href="{rc}#pack" data-umami-event="kit-{k["id"]}-pack">{T(f"Les 3 kits pour {pk['prix']} €, au lieu de {total} €")} {FL}</a></div>') + f'''
  <section class="page bloc" data-bloc>
    <div class="encart-k" data-m><p>{T("Tu préfères pratiquer en direct avec moi ?")}<small>{T("Le cours du mercredi midi : une heure en visio, 29 €.")}</small></p><a class="btn clair" href="{r2}ia-au-quotidien/" data-umami-event="kit-{k["id"]}-cours">Voir le cours {FL}</a></div>
  </section>''' + K.section("Pas prêt ?", "", T("Reçois une fiche gratuite par email"),
            f'<p class="o-avant" data-m>{T("« Écrire un mail délicat », avec le prompt à copier. Tu la gardes, même si tu n" + chr(39) + "achètes rien.")}</p>{rattrapage}<p class="note" style="margin-top:14px">{T("Et chaque jeudi, une grande question sur l" + chr(39) + "IA :")} <a href="{LAB_LETTRE}kit" target="_blank" rel="noopener" data-umami-event="kit-{k["id"]}-lettre">la lettre du jeudi</a>, gratuite.</p>') + \
            '\n  <section class="page bloc" data-bloc><h2 class="t3" data-m style="margin-bottom:clamp(20px,3vw,36px)">Les autres kits</h2><div class="cartes{"" if len(autres) > 2 else " c2"}">' + "".join(carte_kit(K, x, r2, FL, "kit") for x in autres) + "</div></section>" + \
            V.barre_mobile(f'{T(k["court"])} · {k["prix"]}{NB}€', "#acheter", "Je le prends", f'kit-{k["id"]}-barre').replace('aria-label="Réserver"', 'aria-label="Acheter"')
        ecris(k["page"], f'{k["nom"]} · {k["prix"]} € · Isaxio Lab', k["desc"], corps.replace(f'href="{rc}"', f'href="{r2}kits/"').replace(f'href="{rc}#pack"', f'href="{r2}kits/#pack"'), scripts=js(r2))

    # ── après l'achat, et plus tard
    ecris("/kits/merci/", "Merci · Isaxio Lab", "Ton kit arrive par email.", f'''
  <section class="page o-couv merci-p" data-bloc>
    {V.etiquette("Merci")}
    <h1 class="titre" data-m>{V.surligne("Ton kit [arrive par email]")}</h1>
    <p class="chapo" data-m>{T("Ouvre ta boîte mail et clique sur ton lien personnel. Ça prend une minute, parfois un peu plus. Pense à regarder dans les indésirables.")}</p>
  </section>''' + K.section("Et maintenant", "", T("Trois choses simples"), '<ol class="o-pas num">' + "".join(f"<li data-m><span>{i}</span><div>{T(x)}</div></li>" for i, x in enumerate([
        "Ouvre ton kit depuis l'email.", "Lis le mode d'emploi, puis commence par la fiche 1. Cinq minutes suffisent.", "Un passage coince ? Réponds à l'email, c'est moi qui lis."], 1)) + "</ol>"
        + f'<p class="note" data-m style="margin-top:16px">{T("Rien reçu après dix minutes ?")} <a href="../retrouver/">Demande un nouveau lien</a>.</p>') + f'''
  <section class="page bloc" data-bloc>
    <div class="encart-k" data-m><p>{T("Envie de pratiquer avec moi ?")}<small>{T("Le cours du mercredi midi : une heure en visio, 29 €.")}</small></p><a class="btn rouge" href="{r2}ia-au-quotidien/" data-umami-event="merci-kit-cours">Choisir mon mercredi {FL}</a></div>
  </section>''')
    ep = CFG.get("FORM_ENDPOINT", "").rstrip("/")
    ecris("/kits/retrouver/", "Retrouver mes kits · Isaxio Lab", "Reçois un nouveau lien pour ouvrir tes kits.", f'''
  <section class="page o-couv" data-bloc>
    {V.etiquette("Tes kits")}
    <h1 class="titre" data-m>{V.surligne("Retrouver [mes kits]")}</h1>
    <p class="chapo" data-m>{T("Écris l'adresse email de ton achat. Je t'envoie un nouveau lien, valable 24 heures.")}</p>
    <form class="fx" id="f-retrouver" method="post" action="{A(ep)}/espace/lien" data-retrouver style="margin-top:clamp(22px,3vw,34px)">
      <p class="piege" aria-hidden="true"><label>Laisse ce champ vide <input type="text" name="site_web" tabindex="-1" autocomplete="off"></label></p>
      <label for="f-r-e">Email <input type="email" id="f-r-e" name="email" autocomplete="email" required></label>
      <button class="btn rouge" type="submit">Recevoir mon lien {FL}</button>
      <p class="erreur" role="alert" hidden></p>
    </form>
    <p class="fx-merci" role="status" tabindex="-1" hidden></p>
    <p class="note" style="margin-top:18px">{T("Toujours rien ? Écris-moi à")} <a href="{A(K.ecrire(CFG, "Retrouver mes kits"))}">{CFG["EMAIL"]}</a>.</p>
  </section>''', scripts=js(r2))
    ecris("/kits/fiche-offerte/", "Ta fiche gratuite · Isaxio Lab", "Écrire un mail délicat avec l'IA.", f'''
  <section class="page o-couv" data-bloc>
    {V.etiquette("Ta fiche gratuite")}
    <h1 class="titre" data-m>{V.surligne("Écrire un mail [délicat]")}</h1>
    <p class="chapo" data-m>{T("Garde cette page dans tes favoris. Elle vient du kit « L'IA pour tes papiers et courriers ».")}</p>
  </section>
  <section class="page bloc" data-bloc>{rendre_fiche(K, FICHES["email"], "email", "h2")}</section>
  <section class="page bloc" data-bloc>{lien_kit(K, r2, FL, "papiers", "fiche-offerte", "Les 11 autres situations sont dans le kit.")}</section>''', scripts=js(r2))

    # ── anciennes adresses de la boutique (jamais ouvertes)
    for ancien in ("/boutique/", "/boutique/guide-tpe/", "/boutique/kit-parents/", "/boutique/merci/"):
        K.redirection(R, ancien, "/kits/")
    import cgv
    cgv.fabrique(R, K, ecris, offres, CFG, D, SITE)


SOMMAIRES = {
    "papiers": ["Comprendre un courrier administratif", "Répondre à un courrier ou faire une réclamation", "Résumer un contrat avant de signer", "Comparer deux devis", "Contester une facture", "Écrire un mail délicat", "Préparer un rendez-vous important", "Comprendre un formulaire compliqué", "Résilier un abonnement ou une assurance", "Relancer quelqu'un qui ne répond pas", "Trier et classer tes papiers", "Traduire un document"],
    "devoirs": ["Aider aux devoirs sans faire à la place", "Réexpliquer une leçon qu'il n'a pas comprise", "Réviser un contrôle avec un quiz", "Apprendre par cœur sans s'énerver", "Préparer un exposé", "Améliorer une rédaction sans la réécrire", "Construire un planning de révisions", "« C'est l'IA qui a écrit ton devoir ? »", "Expliquer l'IA à un enfant", "Parler des compagnons IA avec un ado", "Choisir un jouet qui parle", "Régler l'âge et les contrôles parentaux", "Écrire les règles de la maison"],
    "budget": ["Préparer ton relevé sans rien dévoiler", "Classer les dépenses d'un mois", "Trouver ce qui déborde", "Traquer les abonnements qui ne servent plus", "Faire baisser une facture", "Dépenser moins en courses sans y passer sa vie", "Prévoir les grosses dépenses de l'année", "Construire un plan d'épargne qui tient", "Passer une fin de mois difficile", "Parler d'argent à deux sans se disputer"],
}
