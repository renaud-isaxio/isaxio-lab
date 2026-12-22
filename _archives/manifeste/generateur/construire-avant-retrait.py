#!/usr/bin/env python3
"""Fabrique l'accueil et la page manifeste de lab.isaxio.com dans la charte papier."""
import re, sys, html as H
import catalogue as K
import vente as V
R = sys.argv[1]
OFFRES, CFG, QUIZ, PRIX = K.charge(R)
REGLES_DATES = V.regles_dates(R)
DATES = V.mercredis(REGLES_DATES)
K.DATES = DATES

P = [
 '<circle cx="24" cy="24" r="17"/><path class="r" d="M24 13v11l8 5"/>',
 '<path d="M17 30c-4-3-6-7-6-11a13 13 0 0 1 26 0c0 4-2 8-6 11v5H17z"/><path class="r" d="M19 41h10M21 45h6"/>',
 '<rect x="5" y="12" width="38" height="26" rx="3"/><path d="M5 15l19 13 19-13"/><path class="r" d="M30 40l5 5 9-11"/>',
 '<path d="M24 6l20 35H4z"/><path class="r" d="M24 19v11M24 35v1"/>',
 '<rect x="9" y="21" width="30" height="22" rx="3"/><path d="M15 21v-6a9 9 0 0 1 18 0v6"/><path class="r" d="M24 29v7"/>',
 '<circle cx="20" cy="20" r="12"/><path d="M29 29l13 13"/><path class="r" d="M20 14v7M20 26v1"/>',
 '<rect x="6" y="9" width="36" height="33" rx="3"/><path d="M6 18h36M15 5v8M33 5v8"/><path class="r" d="M13 26h13M13 33h20"/>',
 '<path d="M6 8h36v25H22l-10 9v-9H6z"/><path class="r" d="M14 17h20M14 24h13"/>',
 '<rect x="4" y="8" width="26" height="17" rx="3"/><rect x="18" y="14" width="26" height="17" rx="3"/><rect class="r" x="10" y="24" width="28" height="18" rx="3"/>',
 '<path d="M11 5h18l8 8v30H11z"/><path d="M29 5v8h8"/><path class="r" d="M17 23h14M17 30h14M17 37h8"/>',
]
def picto(n):
    corps = re.sub(r'<(circle|path|rect) ', r'<\1 pathLength="1" ', P[n - 1])
    return f'<svg class="trait" viewBox="0 0 48 48" aria-hidden="true">{corps}</svg>'
FL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'

# le texte du manifeste vient de la page existante : on ne retape rien
ancien = open(R + '/manifeste/index.html', encoding='utf-8').read()
if 'class="regle" id="regle-1"' not in ancien:
    ancien = open(R + '/.manifeste-source.html', encoding='utf-8').read()
else:
    open(R + '/.manifeste-source.html', 'w', encoding='utf-8').write(ancien)
REGLES = re.findall(r'id="regle-(\d+)">.*?<h3>(.*?)</h3><p>(.*?)</p>', ancien, re.S)
assert len(REGLES) == 10, len(REGLES)
def sec(titre):
    m = re.search(r'<h2>' + re.escape(titre) + r'</h2>(.*?)</section>', ancien, re.S); assert m, titre
    return m.group(1)
POURQUOI = re.findall(r'<p>(.*?)</p>', sec("Pourquoi c'est une IA qui écrit"), re.S)
PREF_SEC = sec("Ce qu'on préfère")
PREF_INTRO, PREF_FIN = re.findall(r'<p>(.*?)</p>', PREF_SEC, re.S)
PREFS = re.findall(r'<li><b>(.*?)</b>, (.*?)</li>', PREF_SEC)
FIN = re.findall(r'<p>(.*?)</p>', sec("Le mot de la fin"), re.S)
SIG = re.findall(r'<p>(.*?)</p>', sec("Signatures"), re.S)
assert len(POURQUOI) == 4 and len(PREFS) == 4 and len(FIN) == 1 and len(SIG) == 3
# le contact passe par l'email (demande de Renaud du 21/12) : seul le lien de contact change, le texte du manifeste reste celui de la source
SIG[2] = re.sub(r'Écris-nous en privé sur Instagram, <a href="https://www\.instagram\.com/isaxio\.lab/"[^>]*>@isaxio\.lab</a>',
                lambda m: f'Écris-nous en privé, à <a href="{K.ecrire(CFG, "Le manifeste")}" data-umami-event="manifeste-email-texte">{CFG["EMAIL"]}</a>', SIG[2])

def coupe(titre):
    if ", " in titre:
        a, b = titre.split(", ", 1); return a + ",", b
    mots = titre.split(); k = (len(mots) + 1) // 2
    for cle in ("avant", "vaut"):
        if cle in mots: k = mots.index(cle)
    return " ".join(mots[:k]), " ".join(mots[k:])

def tete(racine, menu, marque_lien):
    liens = "".join(f'<a href="{h}">{t}</a>' for h, t in menu)
    ico = lambda d: f'<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
    trois = ico('<path d="M4 6h16"/><path d="M4 12h16"/><path d="M4 18h16"/>')   # Lucide « menu »
    croix = ico('<path d="M18 6 6 18"/><path d="m6 6 12 12"/>')                    # Lucide « x »
    # sous 768 px : bouton à trois traits et panneau plein écran (menu-mobile.js), le menu d'ordinateur ne change pas
    panneau = (f'<div class="menu-p" id="menu-p" role="dialog" aria-modal="true" aria-label="Menu" hidden><div class="menu-h page">'
               f'<a class="marque" href="{marque_lien}">Isaxio Lab</a><button class="menu-f" type="button" aria-label="Fermer le menu">{croix}</button></div>'
               f'<nav class="page" aria-label="Menu principal">{liens}</nav>'
               f'<div class="page menu-bas"><a class="btn rouge" href="{racine}ia-au-quotidien/#resa" data-umami-event="menu-mobile-cours">Je choisis mon mercredi <span aria-hidden="true">→</span></a></div></div>')
    return V.bandeau(racine, DATES) + f'''<header class="tete"><div class="page"><div class="filets"><div class="ligne"><a class="marque" href="{marque_lien}">Isaxio Lab</a><nav aria-label="Menu">{liens}</nav><button class="menu-b" type="button" aria-label="Ouvrir le menu" aria-expanded="false" aria-controls="menu-p">{trois}</button></div></div><div class="frise" aria-hidden="true"><u></u><s></s></div></div></header>{panneau}<script src="{racine}menu-mobile.js"></script>'''
def pied(racine):
    return f'''<footer class="pied page"><div class="frise" aria-hidden="true" style="--lu:1"><u></u><s></s></div><div class="l"><img src="{racine}media/isaxio-logo-fonce-fond-clair.svg" alt="Isaxio" width="92" height="20"><nav aria-label="Pied de page"><a href="{racine or './'}">Accueil</a><a href="{racine}gratuit/">Gratuit</a><a href="{racine}manifeste/">Le manifeste</a><a href="{racine}ia-au-quotidien/">Le cours du mercredi midi</a><a href="https://www.instagram.com/isaxio.lab/" target="_blank" rel="noopener">Instagram</a><a href="https://axio-assistant.com/" data-umami-event="pied-axio">Axio, notre assistant IA</a><a href="{racine}ia-au-quotidien/mentions-legales/">Mentions légales</a><a href="{racine}ia-au-quotidien/cgv/">CGV</a></nav></div></footer>''' + V.script_dates(REGLES_DATES) + f'<script defer src="{racine}vente.js"></script>'
def haut(racine, titre, desc, url, css, extra=""):
    return f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titre}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex,nofollow">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{titre}">
<meta property="og:description" content="{desc}">
<link rel="icon" href="{racine}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{racine}apple-touch-icon.png">
<link rel="preload" href="{racine}media/Archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,700..900;1,6..96,600..800&display=swap" media="print" onload="this.media='all'"><noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,700..900;1,6..96,600..800&display=swap"></noscript>
<link rel="stylesheet" href="{racine}lab.css">
<link rel="stylesheet" href="{racine}vente.css">
{extra}<script defer src="https://cloud.umami.is/script.js" data-website-id="991af07d-b9c7-4dd4-945d-59c8b4f9254d"></script>
<style>{css}</style>
</head>
<body>
'''

# ───────────────────────── page du manifeste
CSS_M = '''
.couv{padding-top:clamp(40px,7vw,96px);text-align:center}
.couv .titre{font-size:clamp(60px,12.5vw,190px)}
.couv .pil{margin-top:clamp(22px,3vw,34px)}
.col{max-width:760px;margin:0 auto}
.lettre p{font-size:clamp(19px,1.8vw,23px);line-height:1.5;font-weight:520}
.lettre p+p{margin-top:.9em}
.lettre p:first-child{font-weight:800;font-stretch:88%;font-size:clamp(26px,3.2vw,40px);line-height:1.08;letter-spacing:-.015em}
.centre{text-align:center}
.prefs{margin:clamp(26px,4vw,48px) auto;max-width:980px}
.pf{display:grid;grid-template-columns:1fr 1fr;gap:10px 28px;align-items:baseline;padding:clamp(16px,2.2vw,26px) 0;border-top:2px solid var(--ink)}
.pf:last-child{border-bottom:2px solid var(--ink)}
.pf b{text-align:right;font-weight:850;font-stretch:84%;letter-spacing:-.015em;line-height:1;font-size:clamp(28px,4.4vw,60px)}
.pf span{text-align:left;color:var(--g1);font-weight:560;font-size:clamp(17px,1.9vw,24px);line-height:1.2}
.regles{display:grid}
.rg{display:grid;grid-template-columns:clamp(96px,15vw,210px) 1fr clamp(64px,9vw,120px);gap:clamp(14px,3vw,44px);align-items:start;padding:clamp(26px,4vw,52px) 0;border-top:2px solid var(--ink);scroll-margin-top:96px}
.rg:last-child{border-bottom:2px solid var(--ink)}
.rg .gros{font-size:clamp(76px,12vw,170px);text-decoration:none;display:block;padding-bottom:.12em}
.rg h3{font-weight:800;font-stretch:88%;letter-spacing:-.015em;line-height:1.06;font-size:clamp(26px,3.3vw,44px);text-wrap:balance}
.rg h3 i{font-style:normal;color:var(--g2)}
.rg p{margin-top:14px;font-size:clamp(18px,1.6vw,21px);line-height:1.5;font-weight:520;max-width:36em}
.rg svg{width:100%;fill:none;stroke:var(--ink);stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.rg svg .r{stroke:var(--red);stroke-width:2.4}
.rg:target .gros{color:var(--ink)}
.sig{font-size:clamp(18px,1.7vw,22px);line-height:1.5;font-weight:520}
.sig b{font-weight:800}
.ecris{font-weight:880;font-stretch:76%;font-size:clamp(54px,9vw,130px);line-height:.86;text-transform:uppercase;letter-spacing:-.02em;margin-top:clamp(30px,5vw,60px)}
.fin .tampon{font-size:clamp(60px,11vw,170px);margin:clamp(14px,2vw,26px) 0 0 6px}
.fin .tampon:hover{background:var(--red);color:var(--paper)}
.suite{margin-top:clamp(40px,6vw,70px);display:flex;flex-wrap:wrap;gap:14px;justify-content:center}
@media (max-width:640px){
 .pf{grid-template-columns:1fr;gap:4px}.pf b,.pf span{text-align:left}
 .rg{grid-template-columns:auto 1fr;gap:6px 16px}.rg svg{grid-column:2;grid-row:1;width:64px;justify-self:end;align-self:center}.rg .gros{grid-row:1}.rg>div{grid-column:1/-1}
}
'''
regles = ""
for n, titre, texte in REGLES:
    n = int(n); a, b = coupe(H.unescape(titre))
    regles += f'''
    <article class="rg" id="regle-{n}" data-bloc>
      <a class="gros" href="#regle-{n}" aria-label="Règle {n:02d}" data-m>{n:02d}</a>
      <div><h3 data-m>{a} <i>{b}</i></h3><p data-m>{texte}</p></div>
      {picto(n)}
    </article>'''
prefs = "".join(f'<div class="pf" data-m><b>{a}</b><span>{b}</span></div>' for a, b in PREFS)
manifeste = haut("../", "Le manifeste Isaxio Lab · dix règles pour vivre avec l'IA",
    "Dix règles pour vivre avec l'IA. Écrites par une IA, signées par deux humains.", "https://lab.isaxio.com/manifeste/", CSS_M) + \
tete("../", [("#prefere", "Ce qu'on préfère"), ("#regles", "Les dix règles"), ("#signatures", "Signatures"), ("../", "Isaxio Lab")], "../") + f'''
<main>
  <section class="page couv" data-bloc>
    <h1 class="titre" data-m>Le manifeste<em>Dix règles pour vivre avec l'IA.</em></h1>
    <p class="pil" data-m>Écrites par une IA, signées par deux humains</p>
  </section>

  <section class="page bloc" data-bloc>
    <div class="col">
      <div class="entete" data-m><h2 class="rub">Pourquoi c'est une IA qui écrit</h2></div>
      <div class="lettre">{"".join(f"<p data-m>{p}</p>" for p in POURQUOI)}</div>
    </div>
  </section>

  <section class="page bloc centre" id="prefere" data-bloc>
    <div class="col"><div class="entete" data-m style="justify-content:center"><h2 class="rub">Ce qu'on préfère</h2></div>
    <p class="chapo" data-m style="margin:0 auto">{PREF_INTRO}</p></div>
    <div class="prefs">{prefs}</div>
    <p class="phrase" data-m>{PREF_FIN.replace(". Ce qui", ". <i>Ce qui", 1)}</i></p>
  </section>

  <section class="page bloc" id="regles">
    <div class="entete"><h2 class="rub">Les dix règles</h2><span>10 règles</span></div>
    <div class="regles">{regles}
    </div>
  </section>

  <section class="page bloc" data-bloc>
    <div class="col">
      <div class="entete" data-m><h2 class="rub">Le mot de la fin</h2></div>
      <div class="lettre"><p data-m style="font-size:clamp(22px,2.6vw,32px)">{FIN[0]}</p></div>
    </div>
  </section>

  <section class="page bloc fin" id="signatures" data-bloc>
    <div class="col">
      <div class="entete" data-m><h2 class="rub">Signatures</h2></div>
      <p class="sig" data-m>{SIG[0]}</p>
      <p class="sig" data-m>{SIG[1]}</p>
      <p class="ecris" data-m>Écris-nous</p>
      <a class="tampon" data-t href="{K.ecrire(CFG, "Le manifeste")}" data-umami-event="manifeste-email" aria-label="En privé, par email">En privé</a>
      <p class="sig" data-m style="margin-top:clamp(30px,4vw,48px)">{SIG[2]}</p>
      <div class="suite" style="justify-content:flex-start"><a class="btn" href="../ia-au-quotidien/" data-umami-event="manifeste-cours">Le cours débutant du mercredi midi {FL}</a><a class="btn clair" href="../" data-umami-event="manifeste-accueil">Toutes les formules</a></div>
    </div>
  </section>
</main>
''' + pied("../") + '<script src="../lab.js"></script>\n</body>\n</html>\n'
open(R + '/manifeste/index.html', 'w', encoding='utf-8').write(manifeste)

# ───────────────────────── accueil
CSS_A = '''
.hero .titre{font-size:clamp(44px,6.7vw,100px);white-space:nowrap}
.hero .titre em{font-size:.56em;white-space:nowrap}
.hero{padding-top:clamp(28px,5vw,64px);display:grid;grid-template-columns:minmax(0,1.75fr) minmax(0,1fr);gap:clamp(24px,4vw,64px);align-items:end}
.hero .chapo{margin-top:clamp(20px,2.6vw,32px)}
.hero .actions{margin-top:clamp(22px,3vw,34px);display:flex;flex-wrap:wrap;gap:14px}
.ecran{position:relative;border:3px solid var(--ink);border-radius:18px;overflow:hidden;box-shadow:10px 10px 0 var(--ink);background:var(--g3);aspect-ratio:4/5;transform:rotate(1.2deg)}
.ecran video,.ecran img{width:100%;height:100%;object-fit:cover}
.ecran figcaption{position:absolute;left:12px;bottom:12px;right:12px;background:var(--card);border:2.5px solid var(--ink);border-radius:10px;padding:9px 13px 8px;font-size:15px;font-weight:650;line-height:1.25}
.ecran figcaption b{color:var(--red2);font-weight:800}
.rangs{margin-top:clamp(48px,7vw,96px);display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}
.rang{border-top:2px solid var(--ink);padding:18px 18px 0 0}
.rang span.gros{color:var(--red);margin-top:0}
.rang .gros{font-size:clamp(54px,7vw,104px);display:block;padding-bottom:.14em;white-space:nowrap}
.rang .gros small{font-family:var(--sans);font-weight:800;font-stretch:84%;font-size:.3em;letter-spacing:0;margin-left:.3em;color:var(--ink)}
.rang b{display:block;font-weight:850;font-stretch:84%;font-size:clamp(19px,1.8vw,24px);line-height:1.08}
.rang span{display:block;margin-top:6px;font-size:16px;font-weight:560;color:var(--g1);line-height:1.3}

.choix{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);gap:clamp(24px,4vw,64px);align-items:start}
input[name=qui]{position:absolute;opacity:0;pointer-events:none}
.choix>div{min-width:0}
.qui{display:grid;gap:12px;margin-top:clamp(22px,3vw,36px)}
.qui label{display:flex;align-items:center;justify-content:space-between;gap:16px;cursor:pointer;border:3px solid var(--ink);border-radius:12px;padding:18px 20px 16px;background:var(--card);font-weight:800;font-stretch:88%;font-size:clamp(20px,2vw,26px);line-height:1.1;transition:transform .14s var(--ease),box-shadow .14s var(--ease),background .14s,color .14s}
.qui label small{display:block;font-size:15px;font-weight:600;font-stretch:100%;color:var(--g1);margin-top:5px;transition:color .14s}
.qui label svg{flex:none;width:28px;height:28px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round;transition:transform .2s var(--ease)}
.qui label:hover{transform:translate(-2px,-2px);box-shadow:5px 5px 0 rgba(23,19,15,.2)}
#q1:checked~.choix label[for=q1],#q2:checked~.choix label[for=q2],#q3:checked~.choix label[for=q3]{background:var(--ink);color:var(--paper);box-shadow:6px 6px 0 var(--red);transform:translate(-2px,-2px)}
#q1:checked~.choix label[for=q1] small,#q2:checked~.choix label[for=q2] small,#q3:checked~.choix label[for=q3] small{color:var(--g3)}
#q1:checked~.choix label[for=q1] svg,#q2:checked~.choix label[for=q2] svg,#q3:checked~.choix label[for=q3] svg{transform:translateX(4px)}
#q1:focus-visible~.choix label[for=q1],#q2:focus-visible~.choix label[for=q2],#q3:focus-visible~.choix label[for=q3]{outline:3px solid var(--red);outline-offset:3px}
.fiche{display:none;padding:clamp(22px,2.8vw,34px)}
#q1:checked~.choix .f1,#q2:checked~.choix .f2,#q3:checked~.choix .f3{display:block;animation:pose .45s var(--ease)}
@keyframes pose{from{opacity:0;transform:translateY(14px) rotate(.6deg)}to{opacity:1;transform:none}}
.fiche h3{font-weight:880;font-stretch:76%;text-transform:uppercase;line-height:.94;letter-spacing:-.01em;font-size:clamp(28px,3vw,42px);margin-top:10px;text-wrap:balance}
.fiche dl{margin-top:20px}
.fiche dl div{display:grid;grid-template-columns:8.2em 1fr;gap:14px;padding:11px 0;border-top:2px solid var(--ink);font-size:17px;line-height:1.3}
.fiche dt{font-weight:800;font-stretch:88%;text-transform:uppercase;letter-spacing:.08em;font-size:13px;color:var(--g1);padding-top:3px}
.fiche dd{margin:0;font-weight:600}
.fiche .prix{display:flex;align-items:flex-end;justify-content:space-between;gap:16px;border-top:7px solid var(--ink);margin-top:2px;padding-top:16px}
.fiche .prix .gros{font-size:clamp(60px,7vw,92px);padding-bottom:.08em}
.fiche .prix .gros{white-space:nowrap}
.fiche .prix .gros small{display:block;font-family:var(--sans);font-size:17px;line-height:1.2;font-weight:800;color:var(--ink);letter-spacing:0;margin-top:14px}
.fiche .prix{flex-wrap:wrap}
.fiche .prix .mot{font-family:var(--serif);font-style:italic;font-weight:700;color:var(--red);font-size:clamp(30px,3.4vw,44px);line-height:1}
.fiche ul{margin:16px 0 0;padding:0;list-style:none}
.fiche li{padding:6px 0 6px 26px;position:relative;font-size:17px;line-height:1.3;font-weight:560}
.fiche li::before{content:"";position:absolute;left:0;top:.62em;width:14px;height:3px;background:var(--red)}
.no-js-note{display:none}

.haut-defile{display:flex;align-items:flex-end;justify-content:space-between;gap:20px;flex-wrap:wrap}
.fleches{display:flex;gap:10px}
.fleches button{width:52px;height:52px;border:3px solid var(--ink);border-radius:10px;background:var(--card);color:var(--ink);cursor:pointer;display:grid;place-items:center;transition:transform .14s var(--ease),background .14s,color .14s}
.fleches button svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}
.fleches button:hover{background:var(--ink);color:var(--paper)}
.fleches button:active{transform:scale(.94)}
.avance{height:3px;background:var(--g3);margin-top:22px}
.avance u{display:block;height:3px;background:var(--ink);transform-origin:0 50%;transform:scaleX(.12);transition:transform .2s linear}
.defile{display:flex;gap:clamp(16px,2.4vw,30px);overflow-x:auto;scroll-snap-type:x mandatory;padding:26px var(--marge) 26px;margin:0 calc(var(--marge)*-1);scrollbar-width:none}
.defile::-webkit-scrollbar{display:none}
.vid{flex:none;width:min(300px,72vw);scroll-snap-align:start;scroll-margin-left:var(--marge)}
.vid:nth-child(even){padding-top:46px}
.vid figure{border:3px solid var(--ink);border-radius:14px;overflow:hidden;box-shadow:8px 8px 0 rgba(23,19,15,.16);aspect-ratio:4/5;background:var(--g3)}
.vid img{width:100%;height:100%;object-fit:cover;transition:transform .6s var(--ease)}
.vid:hover img{transform:scale(1.05)}
.vid h3{margin-top:18px;font-weight:800;font-stretch:88%;font-size:22px;line-height:1.1;letter-spacing:-.01em}
.vid p{margin-top:8px;font-size:16px;line-height:1.3;font-weight:560;color:var(--g1)}
.vid p a{color:var(--red2);font-weight:800;text-decoration:none}
.vid p a:hover{text-decoration:underline}

.mani{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:clamp(24px,5vw,80px);align-items:start}
.mani .colle{position:sticky;top:110px}
.mani .colle .chapo{margin-top:18px}
.mani .colle .btn{margin-top:26px}
.liste{list-style:none;padding:0}
.liste li{border-top:2px solid var(--ink)}
.liste li:last-child{border-bottom:2px solid var(--ink)}
.liste a{display:grid;grid-template-columns:clamp(54px,6vw,84px) 1fr 44px;gap:14px;align-items:center;padding:16px 0;text-decoration:none}
.liste .gros{font-size:clamp(40px,4.6vw,62px);padding-bottom:.1em;transition:transform .25s var(--ease)}
.liste b{font-weight:800;font-stretch:88%;font-size:clamp(20px,2.2vw,28px);line-height:1.08;letter-spacing:-.01em}
.liste b i{font-style:normal;color:var(--g2);transition:color .2s}
.liste svg{width:44px;fill:none;stroke:var(--ink);stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.liste svg .r{stroke:var(--red);stroke-width:2.4}
.liste a:hover .gros{transform:translateX(6px)}
.liste a:hover b i{color:var(--ink)}

.nous{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:clamp(24px,5vw,80px);align-items:start}
.lettre{padding:clamp(24px,3.4vw,44px);transform:rotate(-.6deg)}
.lettre p{font-size:clamp(18px,1.6vw,21px);line-height:1.5;font-weight:520}
.lettre p+p{margin-top:.9em}
.lettre .signe{margin-top:26px;display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.lettre .signe img,.lettre .signe .init{width:64px;height:64px;border-radius:50%;border:3px solid var(--ink)}
.lettre .signe img{object-fit:cover}
.lettre .signe img+img{margin-left:-26px}
.lettre .signe .init{display:grid;place-items:center;background:var(--ink);color:var(--paper);font-weight:880;font-stretch:76%;font-size:24px;margin-left:-26px}
.lettre .signe b{font-family:var(--serif);font-style:italic;font-weight:700;font-size:clamp(24px,2.6vw,32px);line-height:1.05;display:block}
.lettre .signe small{font-size:15px;font-weight:600;color:var(--g1)}

.faq details{border-top:2px solid var(--ink)}
.faq details:last-child{border-bottom:2px solid var(--ink)}
.faq summary{cursor:pointer;list-style:none;display:flex;justify-content:space-between;align-items:center;gap:20px;padding:20px 0;font-weight:800;font-stretch:88%;font-size:clamp(21px,2.3vw,30px);line-height:1.1;letter-spacing:-.01em}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"";flex:none;width:26px;height:26px;background:linear-gradient(var(--red),var(--red)) 50%/100% 4px no-repeat,linear-gradient(var(--red),var(--red)) 50%/4px 100% no-repeat;transition:transform .25s var(--ease)}
.faq summary:hover{color:var(--red2)}
.faq details[open] summary::after{transform:rotate(45deg)}
.faq details p{padding:0 0 22px;max-width:40em;font-size:19px;font-weight:520}

.contact{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:clamp(24px,5vw,80px);align-items:end}
.ecris{font-weight:880;font-stretch:76%;font-size:clamp(64px,11vw,170px);line-height:.86;text-transform:uppercase;letter-spacing:-.02em}
.contact .tampon{font-size:clamp(70px,12.5vw,200px);margin:clamp(14px,2vw,26px) 0 0 6px;transition:background .15s,color .15s}
.contact .tampon:hover{background:var(--red);color:var(--paper)}
.etapes{list-style:none;padding:0;counter-reset:e}
.etapes li{counter-increment:e;display:grid;grid-template-columns:44px 1fr;gap:14px;align-items:start;padding:14px 0;border-top:2px solid var(--ink);font-size:19px;font-weight:600;line-height:1.3}
.etapes li::before{content:counter(e);width:40px;height:40px;border-radius:50%;background:var(--ink);color:var(--paper);display:grid;place-items:center;font-weight:800;font-size:20px}
.etapes li:last-child{border-bottom:2px solid var(--ink)}

.t2 em{font-size:.5em}
main{overflow-x:clip}
@media (max-width:860px){
 .hero .titre{font-size:clamp(40px,12.6vw,96px)}
 .hero .titre em{white-space:normal}
 .hero,.choix,.mani,.nous,.contact{grid-template-columns:1fr}
 .hero .ecran{max-width:420px;transform:rotate(.8deg)}
 .rangs{grid-template-columns:1fr 1fr;row-gap:26px}
 .mani .colle{position:static}
 .lettre{transform:none}
}
@media (max-width:480px){.btn{width:100%;justify-content:space-between}.fiche dl div{grid-template-columns:1fr;gap:2px}.tete nav{gap:2px 14px}.tete .ligne{font-size:13px;letter-spacing:.06em}}
'''
RULE = {int(n): H.unescape(t) for n, t, _ in REGLES}
VIDS = [("train", "T'as raté le train de l'IA ?", 1), ("virer", "Une IA peut-elle te virer ?", 3), ("ado", "Ton ado se confie à ChatGPT ?", 4),
        ("jouet", "Un jouet qui parle à ton enfant ?", 5), ("affiches", "Tu as vu les affiches du marché de Noël ?", 8)]
ALT = {"train": "Dessin : une voyageuse seule sur un quai, devant un train à l'arrêt", "virer": "Dessin : une salariée inquiète devant son ordinateur, dans un bureau",
       "ado": "Dessin : un père devant la porte fermée d'une chambre, la nuit", "jouet": "Dessin : un père emballe un ours en peluche au pied du sapin",
       "affiches": "Dessin : une passante regarde une affiche sur un marché de Noël"}
vids = "".join(f'''
      <article class="vid" data-m><figure><img src="media/accueil/{f}.webp" alt="{ALT[f]}" width="800" height="1000" loading="lazy"></figure>
        <h3>{q}</h3><p><a href="manifeste/#regle-{r}">Règle {r}.</a> {RULE[r]}.</p></article>''' for f, q, r in VIDS)
liste = ""
for n in range(1, 11):
    a, b = coupe(RULE[n])
    liste += f'<li data-m><a href="manifeste/#regle-{n}" data-umami-event="accueil-regle-{n}"><span class="gros">{n:02d}</span><b>{a} <i>{b}</i></b>{picto(n)}</a></li>'

FAQ_ACC = [
    ("Par quoi je commence ?", "Par le diagnostic. Il prend deux minutes et te dit où tu en es. Ensuite, le cours du mercredi midi si c'est pour toi, ou le scan offert si c'est pour ton entreprise."),
    ("Je n'y connais vraiment rien, c'est grave ?", "Au contraire. Le cours du mercredi midi est fait pour toi : on part de zéro, sans jargon. Il te faut juste un téléphone ou un ordinateur avec internet."),
    ("Combien ça coûte ?", "Le cours du mercredi coûte 20 €. Une séance rien que pour toi, ou offerte en carte cadeau, coûte 59 €. Pour les dirigeants et les équipes, on en parle d'abord, et les 15 minutes de scan sont offertes."),
    ("Je dirige une petite entreprise, par où je commence ?", None),
    ("C'est pour mes parents, ça marche ?", "Oui. La carte cadeau et la checklist voix clonée sont faites pour ça. La carte leur offre une heure en visio, à leur rythme. La checklist est gratuite, tu peux la leur envoyer dès maintenant."),
    ("Qui a écrit le manifeste ?", "Une IA, Claude. Renaud et Karim l'ont relu et signé. C'est la règle 8 : on dit quand on se sert de l'IA."),
    ("Et mes données, dans tout ça ?", "C'est la règle n°5. On t'apprend ce qu'on ne donne jamais à une IA, et comment régler les outils pour garder la main."),
    ("Je ne suis pas à l'aise avec l'informatique, je vais suivre ?", "Oui. Il te faut un téléphone ou un ordinateur avec internet, c'est tout. On va à ton rythme."),
]
SCAN_R = f"""Par le scan offert : 15 minutes sur ta journée. Pour le réserver, écris-nous en privé à <a href="{K.ecrire(CFG, 'Le scan offert')}">{CFG["EMAIL"]}</a> et raconte-nous ce qui te pèse dans ta semaine."""
faq_acc = "".join(f'<details data-m><summary>{K.T(q)}</summary><p>{K.T(r) if r else SCAN_R}</p></details>' for q, r in FAQ_ACC)
PAIRES = [("L'IA va finir par prendre mon travail.", "J'ai regardé ma journée. Elle me fait gagner une heure sur les mails, pas mon poste.", 7),
          ("Je ne sais même pas quoi lui demander.", "Je lui donne du contexte, et ses réponses sont enfin utiles.", 2),
          ("Ma mère a reçu un appel avec la voix de mon frère.", "On a un mot de passe familial. Elle raccroche et elle rappelle.", 3)]
paires = "".join(f'<div class="boite">{V.bulles(K.typo(av), K.typo(ap), mention="", regle=(n, K.typo(RULE[n])))}</div>' for av, ap, n in PAIRES)
DEFILE = ["comprends l'IA en une heure", "vérifie ce qu'elle te répond", "protège tes parents des arnaques", "gagne du temps sur tes papiers",
          "garde la main sur tes données", "pose enfin les bonnes questions"]
AIG = [("debute", "Je débute", "/ia-au-quotidien/"), ("seul", "Je veux avancer seul, à mon rythme", "/seance/"),
       ("parents", "C'est pour mes parents", "/cadeau/"), ("dirigeant", "Je dirige une entreprise", "/dirigeants/")]
PROCHAIN = f"{DATES[0].day} {V.MOIS[DATES[0].month - 1]}" if DATES else ""
BTN_COURS = f'<a class="btn rouge" href="ia-au-quotidien/#resa" data-umami-event="{{}}-cours">Je choisis mon mercredi {FL}</a>'
BTN_QUIZ = '<a class="btn clair" href="quiz/" data-umami-event="{}-quiz">Je fais le diagnostic (2&nbsp;min)</a>'

accueil = haut("", "Isaxio Lab · coaching en IA, sans peur ni jargon",
    "L'IA entre dans ta vie. Apprends à t'en servir en une heure : le cours débutant du mercredi midi, des séances rien que pour toi, un accompagnement pour les dirigeants.", "https://lab.isaxio.com/", CSS_A, '<link rel="stylesheet" href="catalogue.css">\n') + \
tete("", K.menu(""), "./") + f'''
<main>
  <section class="page" data-bloc>
    <div class="hero-s sombre">
      <div>
        {V.etiquette("Coaching IA · sans peur ni jargon")}
        <h1 data-m>L'IA entre dans ta vie. Apprends à t'en servir <mark class="sl">en une heure</mark>.</h1>
        <p class="chapo" data-m>Un cours débutant le mercredi midi, des séances rien que pour toi, et un accompagnement pour les dirigeants. Avec une règle d'or{K.NBSP}: rien ne part sans toi.</p>
        <div class="actions" data-m>{BTN_COURS.format("hero")}{BTN_QUIZ.format("hero")}</div>
        <p class="preuve" data-m>{K.T(V.PREUVE)}</p>
      </div>
      <figure class="hero-fig" data-m>
        <div class="ecran"><video data-boucle muted loop playsinline preload="none" poster="media/accueil/train-poster.webp" width="540" height="972" aria-label="Extrait animé d'une vidéo d'Isaxio Lab : une voyageuse attend sur un quai, devant un train à l'arrêt"><source src="media/accueil/train.mp4" type="video/mp4"></video></div>
        {V.bulles(K.typo("Je n'ose pas y toucher. J'ai peur pour mes données."), K.typo("Je m'en sers pour mes papiers. Et je sais ce que je ne lui donne jamais."), mention="")}
      </figure>
    </div>
    {V.defilant(DEFILE)}
    {V.aiguillage("", AIG, FL)}
  </section>

  <section class="page bloc" id="change" data-bloc>
    {V.etiquette("Ce qui change")}
    <h2 class="t2" data-m>De la peur à <mark class="sl">l'usage</mark></h2>
    <div class="paires" data-m>{paires}</div>
    <p class="bu-note" data-m style="margin-top:16px">Situations types, pas des témoignages.</p>
  </section>

  <section class="page bloc" id="calcul" data-bloc>
    {V.etiquette("Calcule")}
    <h2 class="t2" data-m>Le temps que l'IA peut <mark class="sl">te rendre</mark></h2>
    {V.simulateur_temps("", FL)}
  </section>
{K.accueil_formules(OFFRES, FL, PRIX, CFG)}{K.accueil_gratuit(OFFRES, FL)}
  <section class="page bloc" id="nous" data-bloc>
    {V.etiquette("Qui nous sommes")}
    <div class="pourquoi">
      <div><h2 class="t2" data-m>Pourquoi on <mark class="sl">fait ça</mark></h2>
      <p class="phrase" data-m style="margin-top:26px">On sait où l'IA aide. <i>Et où elle se trompe.</i></p></div>
      <div class="boite lettre" data-m>
        <p>Pendant quinze ans, on a mené de grands projets digitaux pour de très grandes entreprises. On a vu l'IA y arriver avec des budgets énormes et des équipes entières pour l'accompagner.</p>
        <p>Et autour de nous, on voyait l'inverse. Des gens qui n'osaient pas y toucher. Des dirigeants de petites entreprises qui se sentaient en retard. Des parents inquiets pour leurs enfants, des enfants inquiets pour leurs parents.</p>
        <p>Alors on a fait simple{K.NBSP}: expliquer l'IA comme on l'explique à un ami, sur ses vrais dossiers, avec des règles claires. On les a écrites dans un manifeste. C'est une IA qui l'a rédigé, et on le dit.</p>
        <div class="signe"><img src="media/renaud-160.jpg" alt="Renaud Bertrand" width="64" height="64" loading="lazy"><img src="media/karim-160.jpg" alt="Karim Brixi" width="64" height="64" loading="lazy"><span><b>Renaud et Karim</b><small>Fondateurs d'Isaxio · <a href="https://www.linkedin.com/in/renaud-bertrand-directeur-de-projet-digital/" target="_blank" rel="noopener" data-umami-event="accueil-linkedin">le parcours de Renaud</a> et <a href="https://www.linkedin.com/in/karimbrixi/" target="_blank" rel="noopener" data-umami-event="accueil-linkedin-karim">celui de Karim</a> sur LinkedIn</small></span></div>
      </div>
    </div>
  </section>
{V.temoignages(K.TEMOINS)}
  <section class="page bloc" id="videos" data-bloc>
    {V.etiquette("Les vidéos · sur Instagram")}
    <div class="haut-defile">
      <div><h2 class="t2" data-m>Une peur, <mark class="sl">une règle</mark></h2>
      <p class="chapo" data-m style="margin-top:18px">Chaque vidéo part d'une question que l'IA réveille, remonte le temps pour y répondre, et finit sur une règle du manifeste.</p></div>
      <div class="fleches" data-m><button type="button" data-pas="-1" aria-label="Vidéos précédentes"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12H4M10 6l-6 6 6 6"/></svg></button><button type="button" data-pas="1" aria-label="Vidéos suivantes">{FL}</button></div>
    </div>
    <div class="avance" aria-hidden="true"><u></u></div>
    <div class="defile" tabindex="0" role="region" aria-label="Cinq vidéos d'Isaxio Lab">{vids}
    </div>
    <a class="btn clair" data-m href="https://www.instagram.com/isaxio.lab/" target="_blank" rel="noopener" data-umami-event="accueil-instagram-videos">Voir les vidéos sur Instagram {FL}</a>
  </section>

  <section class="page bloc" id="manifeste" data-bloc>
    {V.etiquette("Le manifeste · 10 règles")}
    <div class="mani">
      <div class="colle">
        <h2 class="t2" data-m>Dix règles<em>pour vivre avec l'IA.</em></h2>
        <p class="chapo" data-m>Écrites par une IA, signées par deux humains. Tout ce qu'on fait avec toi en découle.</p>
        <div class="actions" data-m><a class="btn" href="manifeste/" data-umami-event="accueil-manifeste">Lire le manifeste {FL}</a><a class="btn clair" href="regles/#signer" data-umami-event="accueil-signer">Je signe le manifeste</a></div>
      </div>
      <ol class="liste">{liste}</ol>
    </div>
  </section>

  <section class="page bloc" id="questions" data-bloc>
    {V.etiquette("Tes questions")}
    <h2 class="t2" data-m style="margin-bottom:clamp(20px,3vw,36px)">Avant de <mark class="sl">te lancer</mark></h2>
    <div class="faq">{faq_acc}</div>
  </section>
{V.cloture("Prêt à [apprivoiser l'IA] ?", f'Prochain cours{K.NBSP}: mercredi <span data-prochain>{PROCHAIN}</span>, 12{K.NBSP}h, en visio.', BTN_COURS.format("cloture") + BTN_QUIZ.format("cloture"), ident="contact",
    plus=f'<p class="petit" data-m>Une question{K.NBSP}? Écris-nous en privé à <a href="{K.ecrire(CFG, "Une question")}" data-umami-event="accueil-email">{CFG["EMAIL"]}</a>.</p>')}
</main>
{V.barre_mobile(f'Prochain cours{K.NBSP}: <span data-prochain-court>{V.court(DATES[0]) if DATES else ""}</span>', "ia-au-quotidien/#resa", "Réserver", "accueil-barre")}
''' + pied("") + '<script src="lab.js"></script>\n</body>\n</html>\n'
open(R + '/index.html', 'w', encoding='utf-8').write(accueil)
for nom, s in (("accueil", accueil), ("manifeste", manifeste)):
    corps = re.sub(r'<style>.*?</style>|<script.*?</script>', '', s, flags=re.S)
    print(nom, len(s), 'tiret long:', corps.count('—'), 'point-virgule:', len(re.findall(r';(?![^<]*>)', re.sub(r'&[a-z#0-9]+;', '', corps))))

# ───────────────────────── pages du catalogue (offres, gratuit, règles, quiz, kits)
PAGES, PUBLIEES = K.fabrique(R, dict(haut=haut, tete=tete, pied=pied, picto=picto, FL=FL, RULE=RULE, PREFS=PREFS))
for nom, s in PAGES.items():
    corps = re.sub(r'<style>.*?</style>|<script.*?</script>', '', s, flags=re.S)
    print(nom, len(s), 'tiret long:', corps.count('—'), 'point-virgule:', len(re.findall(r';(?![^<]*>)', re.sub(r'&[a-z#0-9]+;', '', corps))))
print('plan du site :', ' '.join(PUBLIEES))
