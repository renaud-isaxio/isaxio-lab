"""La boutique de lab.isaxio.com (brief du 21/12/2026) : /boutique/, /boutique/guide-tpe/, /boutique/kit-parents/, /boutique/merci/.
Tant que BOUTIQUE_OUVERTE est faux dans _content/config.json, ces pages sont des brouillons : construites, accessibles par leur adresse,
absentes du menu, du plan du site et de tout lien du reste du site."""
import json, os
import vente as V

NBSP = " "


def fabrique(R, o_, K, offres, CFG, PRIX, SITE):
    haut, tete, pied, picto, FL, RULE = (o_[k] for k in ("haut", "tete", "pied", "picto", "FL", "RULE"))
    T, A, typo = K.T, K.A, K.typo
    par_id = {o["id"]: o for o in offres}
    faq_b = json.load(open(R + "/_content/offres.json", encoding="utf-8"))["faq_boutique"]
    pages = {}

    def ecris(chemin, rc, titre, desc, corps, scripts=""):
        css = f'<link rel="stylesheet" href="{rc}catalogue.css">\n'
        doc = haut(rc, titre, desc, SITE + chemin, "", css) + tete(rc, K.menu(rc), rc) + "\n<main>" + corps + "\n</main>\n" + pied(rc) + \
            f'<script src="{rc}lab.js"></script>\n<script src="{rc}catalogue.js"></script>\n{scripts}</body>\n</html>\n'
        os.makedirs(R + chemin, exist_ok=True)
        open(R + chemin + "index.html", "w", encoding="utf-8").write(doc)
        pages[chemin] = doc

    def faq(liste):
        return '<div class="faq">' + "".join(f'<details data-m><summary>{T(q["q"])}</summary><p>{T(q["r"])}</p></details>' for q in liste) + "</div>"

    # ── /boutique/
    rc = "../"
    def carte(o, page):
        p = K.prix_public(o, PRIX)
        pts = "".join(f"<li>{T(x)}</li>" for x in o.get("points_carte", [])[:3])
        return f'''<article class="boite carte">
          <div class="haut-c"><span class="badge">{T(o["badge"])}</span><span class="prix-p">{p[0]}{NBSP}€<span class="vh"> {T(p[1])}</span></span></div>
          <h3>{T(o["nom_carte"])}</h3>
          <p class="pro">{T(o["promesse"])}</p>
          <ul>{pts}</ul>
          <div class="bas"><a class="btn rouge" href="{page}" data-umami-event="boutique-{o["id"]}">{T(o["carte_bouton"] if o["id"] != "cadeau" else "Voir la carte cadeau")} {FL}</a></div>
        </article>'''
    cartes = carte(par_id["guide-tpe"], "guide-tpe/") + carte(par_id["kit-parents"], "kit-parents/") + carte(par_id["cadeau"], rc + "cadeau/")
    corps = f'''
  <section class="page o-couv" data-bloc>
    {V.etiquette("La boutique")}
    <h1 class="titre" data-m>{V.surligne("Des outils pour [avancer seul]")}</h1>
    <p class="chapo" data-m>{T("Pas de liste de prompts à copier. Des guides faits pour des situations de la vraie vie, avec ce que tu demandes, ce que tu vérifies, et quand tu ne t'en sers pas.")}</p>
  </section>
  <section class="page bloc" data-bloc>
    {K.entete("Trois produits", "")}
    <h2 class="vh">Les produits</h2>
    <div class="cartes">{cartes}</div>
  </section>''' + K.section("Notre parti pris", "Règle n°4", "Pourquoi on ne vend pas de prompts",
        f'<p class="o-avant" data-m>{T("Des listes de prompts, il y en a partout, et souvent gratuitement. Ce qui manque, c'est de savoir quoi vérifier et quand ne pas faire confiance. C'est la règle n°4 : l'IA se trompe avec aplomb. Nos guides partent de là.")}</p>'
        f'<p data-m style="margin-top:14px"><a href="{rc}manifeste/#regle-4">Lire la règle n°4</a></p>') + f'''
  <section class="page bloc" data-bloc>
    {K.entete("Tes questions", "")}
    <h2 class="t3" data-m style="margin-bottom:clamp(20px,3vw,36px)">Avant d'acheter</h2>
    {faq(faq_b)}
  </section>
  <section class="page bloc" data-bloc>
    <div class="o-suite" data-m><a class="btn clair" href="{rc}seance/" data-umami-event="boutique-seance">{T("Tu préfères qu'on le fasse ensemble ? Une séance rien que pour toi, 59 €.")} {FL}</a></div>
  </section>'''
    ecris("/boutique/", rc, "La boutique · des guides pour avancer seul avec l'IA · Isaxio Lab",
          "Un guide pour les pros, un kit pour protéger tes parents, une carte cadeau. Des guides faits pour la vraie vie.", corps)

    # ── pages produit
    rc = "../../"
    kw = dict(racine=rc, FL=FL, PRIX=PRIX, CFG=CFG)

    def page_produit(o, avant_prix, bouton_final, barre, suite):
        o2 = dict(o, cta_paiement=dict(o["cta_paiement"], url="#reserver"))   # tous les boutons de la page mènent au bloc d'achat
        s = K.couverture(o2, **kw, second=suite[0]) + K.corps_offre(o2, RULE=RULE, picto=picto, **kw, suite=suite[1])
        bp = K.bloc_prix(o2, rc, FL, PRIX, CFG)
        assert bp in s
        s = s.replace(bp, avant_prix + bouton_final).replace(f'href="{rc}#reserver"', 'href="#reserver"')
        return s.replace('>Réserver</a></aside>', f'>{barre}</a></aside>')

    def achat(o, label, extra=""):
        """Le bloc d'achat : prix + bouton Stripe si le lien existe, sinon message privé (email)."""
        p = K.prix_public(o, PRIX)
        url = o["cta_paiement"].get("url")
        if url:
            btn = f'<a class="btn rouge" href="{A(url)}" data-achat data-umami-event="{o["id"]}-paiement"{extra}>{T(label)} {FL}</a>'
        else:
            btn = f'<a class="btn rouge" href="{A(K.ecrire(CFG, o["nom_carte"]))}" data-achat data-umami-event="{o["id"]}-ecris"{extra}>{T(o["cta"]["label"])} {FL}</a>'
        return p, btn

    # guide : deux cases de renonciation avant le bouton (contenu numérique livré tout de suite)
    o = par_id["guide-tpe"]
    p, btn = achat(o, o["cta_paiement"]["label"], ' aria-disabled="true" tabindex="-1"')
    cases = "".join(f'<label class="coche"><input type="checkbox" data-case> <span>{T(c)}</span></label>' for c in o["retractation"])
    bloc = f'''<div class="boite o-prix achat" data-m data-retract>
        <span class="gros">{p[0]}{NBSP}€<small>{T(p[1])}</small></span>
        <div class="achat-d"><fieldset class="cases"><legend class="vh">Avant le paiement</legend>{cases}</fieldset>{btn}
        <p class="note" data-retract-aide>Coche les deux cases pour continuer. Paiement par Stripe, on ne voit jamais ta carte.</p></div>
      </div>'''
    suite_g = (f'<a class="btn clair" href="{rc}dirigeants/#scan" data-umami-event="guide-scan-haut">Le scan offert (15{NBSP}min)</a>',
               f'<div class="o-suite" data-m><a class="btn clair" href="{rc}dirigeants/#scan" data-umami-event="guide-scan">{T("Tu veux aller plus loin ? Les 15 minutes de scan sont offertes.")} {FL}</a></div>')
    ecris("/boutique/guide-tpe/", rc, "L'IA pour ta petite entreprise · le guide PDF d'Isaxio Lab", o["promesse"],
          page_produit(o, "", bloc, "Je le prends", suite_g))

    # kit en prévente : encadré visible avant le bouton, pas de cases
    o = par_id["kit-parents"]
    p, btn = achat(o, o["cta_paiement"]["label"])
    encadre = f'<div class="boite prevente" data-m><p class="etq">En prévente</p><p>{T(o["prevente"]["encadre"])}</p></div>'
    bloc = f'<div class="boite o-prix" data-m><span class="gros">{p[0]}{NBSP}€<small>{T(p[1])}</small></span>{btn}</div>'
    suite_k = (f'<a class="btn clair" href="{rc}gratuit/#voix" data-umami-event="kit-voix-haut">La checklist gratuite</a>',
               f'<div class="o-suite" data-m><a class="btn clair" href="{rc}gratuit/#voix" data-umami-event="kit-voix">{T("En attendant, la checklist gratuite des 5 réflexes")} {FL}</a>'
               f'<a class="btn clair" href="{rc}cadeau/" data-umami-event="kit-cadeau">{T("C'est pour offrir ? La carte cadeau, une heure avec eux en visio")} {FL}</a></div>')
    ecris("/boutique/kit-parents/", rc, "Protéger tes parents des arnaques à l'IA · le kit d'Isaxio Lab (prévente)", o["promesse"],
          page_produit(o, encadre, bloc, "Précommander", suite_k))

    # ── /boutique/merci/
    corps = f'''
  <section class="page o-couv" data-bloc>
    {V.etiquette("C'est réglé")}
    <h1 class="titre" data-m>{T("Merci, c'est réglé.")}</h1>
    <p class="chapo" data-m>{T("Tu vas recevoir un email de confirmation dans quelques minutes (regarde aussi dans les indésirables). Pour le guide, le lien de téléchargement est dedans. Pour le kit, tu le recevras le 19 février. Pour la carte cadeau, Renaud te l'envoie sous 24 h. Une question ? Réponds simplement à l'email.")}</p>
    <div class="actions" data-m><a class="btn clair" href="../../gratuit/">Les ressources gratuites {FL}</a></div>
  </section>'''
    ecris("/boutique/merci/", "../../", "Merci · Isaxio Lab", "Ton achat est confirmé.", corps)
    return pages
