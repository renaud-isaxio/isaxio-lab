#!/usr/bin/env python3
"""Blocs de vente de lab.isaxio.com (brief du 21/12/2026, refonte « donner envie »).
Bandeau du mois, surligneur, bulles avant / après, simulateurs, aiguillage, clôture sombre, barre mobile.
Les dates des cours viennent de la page du cours (ia-au-quotidien/index.html) : une seule source."""
import datetime as dt, json, re, html as H

MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
MOIS_COURT = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.']
NBSP = " "
PREUVE = "15 ans de projets digitaux chez Accenture, Groupe M6, Canal+ et BPCE · Un manifeste écrit par une IA, signé par deux humains"
MENTION_BULLE = "Situation type, pas un témoignage."
ESTIMATION = "Estimation à partir de tes chiffres. Ça ne garantit aucun résultat."


def esc(s):
    return H.escape(s, quote=False)


def surligne(s):
    """« [mots] » passe au surligneur."""
    return re.sub(r"\[([^\]]+)\]", r'<mark class="sl">\1</mark>', esc(s))


def sans_crochets(s):
    return s.replace("[", "").replace("]", "")


# ───────────────────────── dates des cours (lues dans la page du cours)

def regles_dates(R):
    s = open(R + "/ia-au-quotidien/index.html", encoding="utf-8").read()
    fermees = json.loads(re.search(r"var DATES_FERMEES=(\[[^\]]*\])", s).group(1).replace("'", '"'))
    h, m = re.search(r"var LIMITE_JOUR_MEME=\{h:(\d+),m:(\d+)\}", s).groups()
    return {"fermees": fermees, "limite": [int(h), int(m)]}


def mercredis(regles, n=12, maintenant=None):
    now = maintenant or dt.datetime.now()
    d = now.date()
    ecart = (2 - d.weekday()) % 7
    if ecart == 0 and (now.hour, now.minute) >= tuple(regles["limite"]):
        ecart = 7
    d += dt.timedelta(days=ecart)
    out = []
    while len(out) < n:
        if d.isoformat() not in regles["fermees"]:
            out.append(d)
        d += dt.timedelta(days=7)
    return out


def mois_vitrine(dates, aujourdhui=None):
    """Le mois montré dans le bandeau : celui en cours tant qu'il lui reste au moins deux cours, sinon le suivant."""
    t = aujourdhui or dt.date.today()
    par_mois = {}
    for x in dates:
        par_mois.setdefault((x.year, x.month), []).append(x)
    cles = sorted(par_mois)
    if not cles:
        return None, []
    k = cles[0]
    if len(par_mois[k]) < 2 and len(cles) > 1:
        k = cles[1]
    return (k == (t.year, t.month)), par_mois[k]


def texte_bandeau(dates, aujourdhui=None):
    courant, liste = mois_vitrine(dates, aujourdhui)
    if not liste:
        return ""
    m = MOIS[liste[0].month - 1]
    tete = "Ce mois-ci au Lab" if courant else "En " + m + " au Lab"
    n = len(liste)
    if n == 1:
        corps = f"1 cours débutant, le mercredi {liste[0].day} {m}"
    else:
        corps = f"{n} cours débutants, du mercredi {liste[0].day} au mercredi {liste[-1].day} {m}"
    return f"{tete} · {corps}"


def court(x):
    return f"mer. {x.day} {MOIS_COURT[x.month - 1]}"


def script_dates(regles):
    """Le même calcul que la page du cours, dans le navigateur : le bandeau et les pastilles restent à jour sans reconstruire le site."""
    return f'<script>window.LAB_DATES={json.dumps(regles)};</script>'


# ───────────────────────── blocs

def bandeau(racine, dates):
    t = texte_bandeau(dates)
    if not t:
        return ""
    return (f'<aside class="bandeau" data-bandeau aria-label="Les prochains cours"><div class="page"><a href="{racine}ia-au-quotidien/#resa" data-umami-event="bandeau">'
            f'<span data-b-texte>{esc(t)}</span> <b>Je réserve <span aria-hidden="true">→</span></b></a></div></aside>')


def etiquette(t, cls=""):
    return f'<p class="etq{(" " + cls) if cls else ""}" data-m>{esc(t)}</p>'


def bulles(avant, apres, mention=MENTION_BULLE, regle=None, racine=""):
    r = ""
    if regle:
        n, txt = regle
        r = f'<p class="bu-regle"><a href="{racine}manifeste/#regle-{n}">Règle {n}</a> · {esc(txt)}</p>'
    m = f'<p class="bu-note">{esc(mention)}</p>' if mention else ""
    return f'''<div class="bulles" data-m>
        <p class="bu av"><small>Avant</small>{esc(avant)}</p>
        <p class="bu ap"><small>Après</small>{esc(apres)}</p>{r}{m}
      </div>'''


def defilant(items):
    lis = "".join(f"<li>{esc(x)}</li>" for x in items)
    return f'''<div class="defilant" data-defilant>
    <ul class="piste">{lis}</ul><ul class="piste" aria-hidden="true">{lis}</ul>
  </div>'''


def aiguillage(racine, choix, FL):
    liens = "".join(f'<a class="aig" href="{racine}{u.lstrip("/")}" data-umami-event="aiguillage-{k}">{esc(t)} {FL}</a>' for k, t, u in choix)
    return f'<nav class="aiguillage" aria-labelledby="tu-es"><p class="etq" id="tu-es">Tu es :</p><div class="aigs">{liens}</div></nav>'


def champ_nombre(ident, libelle, valeur, mini, maxi, pas, unite):
    return (f'<label class="sim-champ" for="{ident}"><span>{esc(libelle)}</span>'
            f'<span class="sim-saisie"><input type="number" id="{ident}" inputmode="decimal" value="{valeur}" min="{mini}" max="{maxi}" step="{pas}"><i>{esc(unite)}</i></span></label>')


def champ_part(ident, valeur=20):
    return (f'<label class="sim-champ" for="{ident}"><span>Part que l\'IA peut te préparer en premier jet</span>'
            f'<span class="sim-curseur"><input type="range" id="{ident}" min="10" max="50" step="5" value="{valeur}"><output for="{ident}">{valeur}{NBSP}%</output></span></label>')


def heures_an(heures, part):
    return round(heures * part / 100 * 47)


def simulateur_temps(racine, FL):
    h = heures_an(2 + 1 + 1, 20)
    return f'''<div class="sim boite" data-sim="temps" data-m>
      <div class="sim-entrees">
        {champ_nombre("s-mails", "Mails et messages à écrire, par semaine", 2, 0, 40, 0.5, "h")}
        {champ_nombre("s-papiers", "Papiers et courriers à comprendre ou rédiger, par semaine", 1, 0, 40, 0.5, "h")}
        {champ_nombre("s-orga", "Recherches et organisation (repas, voyages, planning), par semaine", 1, 0, 40, 0.5, "h")}
        {champ_part("s-part")}
      </div>
      <div class="sim-res sombre" aria-live="polite">
        <p class="sim-chiffre"><span class="mono" data-r="h">{h}</span> heures par an</p>
        <p class="sim-sous">soit environ <span class="mono" data-r="j">{round(h / 7)}</span> journées.</p>
        <p class="sim-note">{esc(ESTIMATION)}</p>
        <p class="sim-suite">Et ces heures, tu les passes à autre chose. Pour savoir par où commencer, le cours du mercredi dure une heure.</p>
        <a class="btn rouge" href="{racine}ia-au-quotidien/#resa" data-umami-event="simulateur-cours">Je choisis mon mercredi {FL}</a>
      </div>
    </div>'''


def simulateur_paperasse(bouton_scan):
    h = heures_an(6, 20)
    euros = format(round(6 * 20 / 100 * 47 * 50), ",").replace(",", NBSP)  # valeur calculée sur les heures avant arrondi : 56,4 heures fois 50, soit 2 820
    return f'''<div class="sim boite" data-sim="paperasse" data-m>
      <div class="sim-entrees">
        {champ_nombre("p-heures", "Heures par semaine sur les devis, mails, relances et comptes rendus", 6, 0, 60, 0.5, "h")}
        {champ_nombre("p-valeur", "Ce que vaut une heure de ton temps", 50, 0, 1000, 5, "€")}
        {champ_part("p-part")}
      </div>
      <div class="sim-res sombre" aria-live="polite">
        <p class="sim-chiffre"><span class="mono" data-r="h">{h}</span> heures par an</p>
        <p class="sim-sous">soit <span class="mono" data-r="e">{euros}</span>{NBSP}€ de ton temps.</p>
        <p class="sim-note">{esc(ESTIMATION)}</p>
        <p class="sim-suite">On regarde ensemble où sont ces heures, en 15 minutes offertes.</p>
        {bouton_scan}
      </div>
    </div>'''


def pastilles_dates(racine, dates, n=4):
    return '<div class="pastilles" data-pastilles>' + "".join(
        f'<a class="pastille" href="{racine}ia-au-quotidien/?mercredi={x.isoformat()}#resa" data-umami-event="pastille-date">{court(x)}</a>' for x in dates[:n]) + "</div>"


def temoignages(liste, offre=None, mini=3):
    """Rien tant qu'il n'y a pas trois vrais témoignages (pour cette offre, sur une page d'offre)."""
    t = [x for x in liste if offre is None or x.get("offre") == offre]
    if len(t) < mini:
        return ""
    cartes = "".join(f'<figure class="boite temoin" data-m><blockquote>« {esc(x["phrase"])} »</blockquote>'
                     f'<figcaption><b>{esc(x["prenom"])}</b>, {esc(x["qui"])}</figcaption></figure>' for x in t)
    return f'''
  <section class="page bloc" data-bloc>
    {etiquette("Ils ont commencé")}
    <h2 class="t2" data-m>Ce qu'ils <mark class="sl">en disent</mark></h2>
    <div class="cartes temoins">{cartes}</div>
  </section>'''


def cloture(titre, phrase, boutons, ident="cloture", plus=""):
    return f'''
  <section class="page bloc" id="{ident}" data-bloc>
    <div class="cloture sombre" data-cloture>
      <h2 class="t2" data-m>{surligne(titre)}</h2>
      <p class="chapo" data-m>{phrase}</p>
      <div class="actions" data-m>{boutons}</div>{plus}
    </div>
  </section>'''


def barre_mobile(texte, lien, libelle, evt):
    return (f'<aside class="barre-mob" data-barre hidden aria-label="Réserver"><span data-barre-texte>{texte}</span>'
            f'<a class="btn rouge" href="{lien}" data-umami-event="{evt}">{esc(libelle)}</a></aside>')
