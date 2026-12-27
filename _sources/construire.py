#!/usr/bin/env python3
"""Fabrique l'accueil et les pages du catalogue de lab.isaxio.com dans la charte papier."""
import json, re, sys, html as H
import catalogue as K
import vente as V
R = sys.argv[1]
OFFRES, CFG, QUIZ, PRIX = K.charge(R)
REGLES_DATES = V.regles_dates(R)
DATES = V.mercredis(REGLES_DATES)
K.DATES = DATES

FL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'

def tete(racine, menu, marque_lien):
    liens = "".join(f'<a href="{h}">{t}</a>' for h, t in menu)
    ico = lambda d: f'<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
    trois = ico('<path d="M4 6h16"/><path d="M4 12h16"/><path d="M4 18h16"/>')   # Lucide « menu »
    croix = ico('<path d="M18 6 6 18"/><path d="m6 6 12 12"/>')                    # Lucide « x »
    # sous 1100 px : bouton à trois traits et panneau plein écran (menu-mobile.js), le menu d'ordinateur ne change pas
    panneau = (f'<div class="menu-p" id="menu-p" role="dialog" aria-modal="true" aria-label="Menu" hidden><div class="menu-h page">'
               f'<a class="marque" href="{marque_lien}">Isaxio Lab</a><button class="menu-f" type="button" aria-label="Fermer le menu">{croix}</button></div>'
               f'<nav class="page" aria-label="Menu principal">{liens}</nav>'
               f'<div class="page menu-bas"><a class="btn clair" href="{racine}ia-au-quotidien/#resa" data-umami-event="menu-mobile-cours">Je choisis mon mercredi <span aria-hidden="true">→</span></a></div></div>')
    return V.bandeau(racine, DATES) + f'''<header class="tete"><div class="page"><div class="filets"><div class="ligne"><a class="marque" href="{marque_lien}">Isaxio Lab</a><nav aria-label="Menu">{liens}</nav><button class="menu-b" type="button" aria-label="Ouvrir le menu" aria-expanded="false" aria-controls="menu-p">{trois}</button></div></div><div class="frise" aria-hidden="true"><u></u><s></s></div></div></header>{panneau}<script src="{racine}menu-mobile.js"></script>'''
def pied(racine):
    return f'''<footer class="pied page"><div class="frise" aria-hidden="true" style="--lu:1"><u></u><s></s></div><div class="l"><img src="{racine}media/isaxio-logo-fonce-fond-clair.svg" alt="Isaxio" width="92" height="20"><nav aria-label="Pied de page"><a href="{racine or './'}">Accueil</a><a href="{racine}quiz/">Le diagnostic gratuit</a><a href="{racine}kits/">Les kits</a><a href="{racine}kits/retrouver/">Retrouver mes kits</a><a href="{racine}gratuit/">Gratuit</a><a href="{racine}famille/" data-umami-event="pied-famille">Pour mes parents</a><a href="{racine}ia-au-quotidien/">Le cours du mercredi midi</a><a href="{racine}programme/">Le programme 4 semaines</a><a href="{racine}cercle/" data-umami-event="pied-cercle">Le Cercle</a><a href="https://isaxiolab.substack.com/" target="_blank" rel="noopener" data-umami-event="pied-substack">La lettre du jeudi</a><a href="https://www.instagram.com/isaxio.lab/" target="_blank" rel="noopener">Instagram</a><a href="https://axio-assistant.com/" data-umami-event="pied-axio">Axio, notre assistant IA</a><a href="{racine}ia-au-quotidien/mentions-legales/">Mentions légales</a><a href="{racine}cgv/">CGV</a></nav></div></footer>''' + V.script_dates(REGLES_DATES) + f'<script defer src="{racine}vente.js"></script>'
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
<meta property="og:image" content="https://lab.isaxio.com/media/partage-lab.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{racine}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{racine}apple-touch-icon.png">
<link rel="preload" href="{racine}media/Archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,700..900;1,6..96,600..800&display=swap" media="print" onload="this.media='all'"><noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,700..900;1,6..96,600..800&display=swap"></noscript>
<link rel="stylesheet" href="{racine}lab.css">
<link rel="stylesheet" href="{racine}vente.css">
{extra}<script defer src="https://cloud.umami.is/script.js" data-website-id="29bf7d10-8da7-42fb-9bdd-e0039ee287e5"></script>
<style>{css}</style>
</head>
<body>
'''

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
.btn.cta{flex-direction:column;align-items:flex-start;gap:6px;text-align:left;max-width:30em;padding:16px 22px 15px}
.btn.cta .cta-l{font-size:15px;font-weight:650;font-stretch:96%;letter-spacing:0;text-transform:none;line-height:1.25}
.btn.cta b{display:flex;align-items:center;gap:12px;font-size:19px;font-weight:850}
.lien-sec{display:inline-block;margin-top:14px;font-weight:700;font-size:16px;color:inherit;text-underline-offset:3px}
.sombre .lien-sec{color:var(--paper)}
.ancres{display:flex;flex-wrap:wrap;gap:8px 22px;margin-top:clamp(18px,2.4vw,28px);font-size:15px;font-weight:700}
.ancres a{color:inherit;text-decoration:none;border-bottom:2px solid currentColor;padding-bottom:1px;opacity:.85}
.ancres a:hover{opacity:1}
.encart-pro{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px 24px;margin-top:clamp(22px,3vw,36px);padding:clamp(18px,2.4vw,26px);border:3px solid var(--ink);border-radius:14px;background:var(--card)}
.encart-pro p{font-weight:850;font-stretch:84%;font-size:clamp(22px,2.4vw,30px);line-height:1.05}
.encart-pro small{display:block;font-family:var(--sans);font-weight:600;font-stretch:100%;font-size:16px;color:var(--g1);margin-top:6px}
.vid a{color:inherit;text-decoration:none;display:block}
.gratuit-acc .carte-form{grid-column:1/-1;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.4fr);gap:8px clamp(20px,3vw,44px);align-items:start}
.gratuit-acc .carte-form>.rub,.gratuit-acc .carte-form>h3,.gratuit-acc .carte-form>.pro{grid-column:1}
.gratuit-acc .carte-form>form,.gratuit-acc .carte-form>.fx-merci{grid-column:2;grid-row:1/span 4}
.gratuit-acc .carte-form fieldset{display:flex;flex-wrap:wrap;gap:8px}
.gratuit-acc .carte-form fieldset legend{width:100%}
.gratuit-acc .carte-form fieldset label{flex:1 1 13em}
.vid .voir{display:block;margin-top:6px;color:var(--red2);font-weight:800}
@media (max-width:860px){.gratuit-acc .carte-form{grid-template-columns:1fr}.gratuit-acc .carte-form>form,.gratuit-acc .carte-form>.fx-merci{grid-column:1;grid-row:auto}}
.vid a:hover h3{color:var(--red2)}
main{overflow-x:clip}
@media (max-width:860px){
 .hero .titre{font-size:clamp(40px,12.6vw,96px)}
 .hero .titre em{white-space:normal}
 .hero,.choix,.nous,.contact{grid-template-columns:1fr}
 .hero .ecran{max-width:420px;transform:rotate(.8deg)}
 .rangs{grid-template-columns:1fr 1fr;row-gap:26px}
 .lettre{transform:none}
}
@media (max-width:480px){.btn{width:100%;justify-content:space-between}.btn.cta{max-width:none}.fiche dl div{grid-template-columns:1fr;gap:2px}.tete nav{gap:2px 14px}.tete .ligne{font-size:13px;letter-spacing:.06em}}
'''
# une entrée par vidéo publiée, la plus récente en premier (complété par lab_videos.py du Radar, le soir de chaque publication)
VIDS = sorted(json.load(open(R + '/_content/videos.json', encoding='utf-8')), key=lambda v: v["publie_le"], reverse=True)
vids = "".join(f'''
      <article class="vid" data-m><a href="{H.escape(v.get("reel") or CFG["INSTAGRAM"])}" target="_blank" rel="noopener" data-umami-event="video-{v["fichier"]}"><figure><img src="media/accueil/{v["fichier"]}.webp" alt="{H.escape(v["alt"])}" width="800" height="1000" loading="lazy"></figure>
        <h3>{K.T(v["titre"])}</h3><p>{K.T(v["apprend"])} <span class="voir">Voir le reel</span></p></a></article>''' for v in VIDS)

# les prix de la FAQ suivent la règle d'or : ceux des liens de paiement en place (offres.json)
_P = {o["id"]: o for o in OFFRES}
_pc, _pk, _pg, _pp = (K.prix_texte(_P[i]) for i in ("cours-mercredi", "coaching", "cadeau", "programme"))
COUT = f"Les kits pratiques coûtent de {K.KT.mini()} € à {K.KT.maxi()} €, {'les trois ensemble' if all(k['prix'] is None or not k.get('hors_pack') for k in K.KT.D['kits']) else 'le pack de 3 à'} {K.KT.D['pack']['prix']} €. " + \
    (f"Le cours du mercredi coûte {_pc}. " if _pc else "") + \
    (f"Le programme 4 semaines coûte {_pp}. " if _pp else "Le programme 4 semaines démarre en février, écris-moi pour réserver ta place. ") + \
    (f"Un coaching individuel coûte {_pk}" + (f", la carte cadeau aussi. " if _pg == _pk else (f", la carte cadeau {_pg}. " if _pg else ". ")) if _pk else "") + \
    "Pour les dirigeants et les équipes, c'est sur devis, après un scan offert de 15 minutes."
FAQ_ACC = [
    ("Par quoi je commence ?", "Par le cours du mercredi midi si tu débutes. Tu veux d'abord savoir où tu en es ? Le diagnostic gratuit prend deux minutes."),
    ("Je n'y connais vraiment rien, c'est grave ?", "Au contraire. Le cours du mercredi midi est fait pour toi : je pars de zéro, sans jargon. Il te faut juste un téléphone ou un ordinateur avec internet."),
    ("Je suis vraiment nul en informatique, c'est pour moi ?", "Oui. Il te faut un téléphone ou un ordinateur avec internet. Je pars de zéro et je vais à ton rythme."),
    ("Combien ça coûte ?", COUT),
    ("Je dirige une petite entreprise, par où je commence ?", None),
    ("C'est pour mes parents, ça marche ?", "Oui. La carte cadeau et la checklist voix clonée sont faites pour ça. La carte leur offre une heure en visio, à leur rythme. La checklist est gratuite, tu peux la leur envoyer dès maintenant."),
    ("Je préfère avancer seul, c'est possible ?", "Oui. Les kits sont faits pour ça : une fiche par situation, le prompt à copier, ce que tu vérifies et le piège à éviter. Tu les ouvres quand tu veux."),
    ("Et mes données, dans tout ça ?", "Je t'apprends ce qu'il ne faut jamais donner à une IA, et comment régler tes outils pour garder la main."),
]
if CFG.get("GARANTIE"):   # seulement après « garantie validée » (et la garantie écrite dans les CGV)
    FAQ_ACC.append(("Et si le cours ne me plaît pas ?", "Satisfait ou remboursé. " + V.GARANTIE))
SCAN_R = f"""Par le scan offert : 15 minutes sur ta journée, pour voir où l'IA te ferait gagner du temps. Tout est sur <a href="pro/" data-umami-event="faq-pro">la page pour les pros</a>."""
LIENS_R = {"C'est pour mes parents, ça marche ?": ' <a href="famille/" data-umami-event="faq-famille">Tout ce qui existe pour eux est ici</a>.'}
faq_acc = "".join(f'<details data-m><summary>{K.T(q)}</summary><p>{(K.T(r) if r else SCAN_R) + LIENS_R.get(q, "")}</p></details>' for q, r in FAQ_ACC)
PAIRES = [("L'IA va finir par prendre mon travail.", "J'ai regardé ma journée. Elle me fait gagner une heure sur les mails, pas mon poste."),
          ("Je ne sais même pas quoi lui demander.", "Je lui donne du contexte, et ses réponses sont enfin utiles."),
          ("Ma mère a reçu un appel avec la voix de mon frère.", "On a un mot de passe familial. Elle raccroche et elle rappelle.")]
paires = "".join(f'<div class="boite">{V.bulles(K.typo(av), K.typo(ap), mention="")}</div>' for av, ap in PAIRES)
DEFILE = ["ne passe pas à côté", "n'aie plus peur", "prends-la en main", "comprends en une heure", "gagne du temps chaque jour",
          "vérifie ce qu'elle te répond", "protège tes proches des arnaques", "brille au travail"]
PORTES = [
    ("Ne passe pas à côté", "Tu sens que ça bouge sans toi ? En une heure, tu rattrapes tout.", ("/ia-au-quotidien/", "cours"),
     [("Le cours du mercredi midi", "/ia-au-quotidien/", "cours")]),
    ("N'en aie plus peur", "Tes données, les arnaques, tes enfants : tu sais enfin ce qui est risqué et ce qui ne l'est pas.", ("/gratuit/", "gratuit"),
     [("Les checklists gratuites", "/gratuit/", "gratuit"), ("Le coaching rien que pour toi", "/coaching/", "coaching")]),
    ("Prends-la en main", "Au quotidien comme au travail, tu passes de spectateur à celui qu'on vient voir.", ("/programme/", "programme"),
     [("Le programme 4 semaines", "/programme/", "programme"), ("Pour les dirigeants", "/dirigeants/", "dirigeants")]),
]
PORTES = [(K.typo(t), K.typo(p), pr, au) for t, p, pr, au in PORTES]
PROCHAIN = f"{DATES[0].day} {V.MOIS[DATES[0].month - 1]}" if DATES else ""
# Un seul appel principal (brief refonte « vendre mieux ») : le prochain cours, sa date, son prix, et le paiement direct.
# La date vient de PROCHAIN_COURS (config.json) puis des mercredis suivants. Le navigateur la remet à jour sans reconstruire (vente.js).
_D0 = DATES[0] if DATES else None
_ISO0 = _D0.isoformat() if _D0 else ""
_LIEN_C = _P["cours-mercredi"].get("lien_stripe")
def CTA(evt):
    return K.CTA_COURS("", evt)
BTN_QUIZ = f'<a class="btn clair" href="quiz/" data-umami-event="{{}}-quiz">{K.T(K.BOUTON_DIAG)}</a>'
ANCRES = ('<nav class="ancres" aria-label="Aller à" data-m><a href="#sauras" data-umami-event="ancre-cote">Ne passe pas à côté</a>'
          '<a href="#gratuit" data-umami-event="ancre-peur">N\'en aie plus peur</a><a href="#formules" data-umami-event="ancre-main">Prends-la en main</a></nav>')
SIMU = re.sub(r'<a class="btn rouge" href="ia-au-quotidien/#resa" data-umami-event="simulateur-cours">.*?</a>', lambda m: CTA("simulateur"), V.simulateur_temps("", FL), flags=re.S)

accueil = haut("", "Isaxio Lab · Prends l'IA en main, sans peur ni jargon",
    "Cours d'une heure en visio le mercredi midi, programme de 4 semaines, coaching individuel et accompagnement des dirigeants. Pour ne pas passer à côté de l'IA et t'en servir au quotidien comme au travail.",
    "https://lab.isaxio.com/", CSS_A, '<link rel="stylesheet" href="catalogue.css">\n') + \
tete("", K.menu(""), "./") + f'''
<main>
  {K.KT.une_accueil(K, FL)}
  <section class="page" data-bloc>
    <div class="hero-s sombre">
      <div>
        {V.etiquette("Coaching IA · cours, programme et coaching")}
        <h1 data-m>Ne passe pas à côté de l'IA. <mark class="sl">Prends-la en main.</mark></h1>
        <p class="chapo" data-m>{K.T("Plus de peur, plus de jargon. En une heure, tu prends les 3 réflexes : demander, vérifier, protéger. Ensuite, tu t'en sers tous les jours, pour toi, ta famille et ton travail.")}</p>
        <div class="actions" data-m>{CTA("hero")}{BTN_QUIZ.format("hero")}</div>
        {V.report(K.typo)}
        <p class="preuve" data-m>{K.T(V.PREUVE)}</p>
        {ANCRES}
      </div>
      <figure class="hero-fig" data-m>
        <div class="ecran"><video data-boucle muted loop playsinline preload="none" poster="media/accueil/train-poster.webp" width="540" height="972" aria-label="Extrait animé d'une vidéo d'Isaxio Lab : une voyageuse attend sur un quai, devant un train à l'arrêt"><source src="media/accueil/train.mp4" type="video/mp4"></video></div>
        {V.bulles(K.typo("Tout le monde en parle, et moi je n'y comprends rien."), K.typo("Je m'en sers tous les jours. Mails, papiers, réunions : je gagne un temps fou."), mention="")}
      </figure>
    </div>
    {V.defilant(DEFILE)}
  </section>

  <section class="page bloc" id="question" data-bloc>
    {V.etiquette("La vraie question")}
    <div class="question">
      <h2 class="t2" data-m>{V.surligne(K.typo("Tu vas la [subir], ou la [maîtriser] ?"))}</h2>
      <div>
        <p class="chapo" data-m>{K.T("L'IA est déjà dans ton téléphone, ta boîte mail, les devoirs de tes enfants et les outils de ton entreprise. Elle ne va pas repartir. La question n'est plus de savoir si tu vas t'en servir. C'est de savoir si tu la subis, ou si tu la maîtrises.")}</p>
      </div>
    </div>
  </section>


  <section class="page bloc" id="change" data-bloc>
    {V.etiquette("Ce qui change")}
    <h2 class="t2" data-m>De la peur à <mark class="sl">l'usage</mark></h2>
    <div class="paires" data-m>{paires}</div>
    <p class="bu-note" data-m style="margin-top:16px">Situations types, pas des témoignages.</p>
  </section>
{V.methode(K.typo)}

  <section class="page bloc" id="sauras" data-bloc>
    {V.etiquette("Après ton premier cours")}
    <h2 class="t2" data-m>{V.surligne("Ce que tu sauras [faire]")}</h2>
    {V.sauras([(i, K.typo(t)) for i, t in V.SAURAS_COURS])}
    <div class="actions sauras-bas" data-m>{CTA("sauras")}</div>
  </section>

  <section class="page bloc" id="calcul" data-bloc>
    {V.etiquette("Calcule")}
    <h2 class="t2" data-m>Le temps que l'IA peut <mark class="sl">te rendre</mark></h2>
    {SIMU}
  </section>
{K.accueil_formules(OFFRES, FL, PRIX, CFG)}{K.FM.accueil(K, FL, _pg)}{K.accueil_gratuit(OFFRES, FL, CFG)}
  <section class="page bloc" id="nous" data-bloc>
    {V.etiquette("Qui on est")}
    <div class="pourquoi">
      <div><h2 class="t2" data-m>Pourquoi <mark class="sl">on fait ça</mark></h2>
      <p class="phrase" data-m style="margin-top:26px">On sait où l'IA aide. <i>Et où elle se trompe.</i></p></div>
      <div class="boite lettre" data-m>
        <p>Pendant quinze ans, on a mené de grands projets digitaux pour de très grandes entreprises. On a vu l'IA y arriver avec des budgets énormes et des équipes entières pour l'accompagner.</p>
        <p>Et autour de nous, on voyait l'inverse. Des gens qui n'osaient pas y toucher. Des dirigeants de petites entreprises qui se sentaient en retard. Des parents inquiets pour leurs enfants, des enfants inquiets pour leurs parents.</p>
        <p>Alors on a décidé de faire simple{K.NBSP}: expliquer l'IA comme on l'explique à un ami, sur ses vrais dossiers, pour que chacun la prenne en main. Pas dans six mois. Maintenant.</p>
        <div class="signe"><img src="media/renaud-160.jpg" alt="Renaud Bertrand" width="64" height="64" loading="lazy"><img src="media/karim-160.jpg" alt="Karim Brixi" width="64" height="64" loading="lazy"><span><b>Renaud et Karim</b><small>Fondateurs d'Isaxio · <a href="https://www.linkedin.com/in/renaud-bertrand-directeur-de-projet-digital/" target="_blank" rel="noopener" data-umami-event="accueil-linkedin">le parcours de Renaud</a> et <a href="https://www.linkedin.com/in/karimbrixi/" target="_blank" rel="noopener" data-umami-event="accueil-linkedin-karim">celui de Karim</a> sur LinkedIn</small></span></div>
      </div>
    </div>
  </section>

  <section class="page bloc" id="videos" data-bloc>
    {V.etiquette("Les vidéos · sur Instagram")}
    <div class="haut-defile">
      <div><h2 class="t2" data-m>L'IA expliquée <mark class="sl">en une minute</mark></h2>
      <p class="chapo" data-m style="margin-top:18px">Chaque vidéo part d'une question que tout le monde se pose, et y répond simplement, sans jargon.</p></div>
      <div class="fleches" data-m><button type="button" data-pas="-1" aria-label="Vidéos précédentes"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12H4M10 6l-6 6 6 6"/></svg></button><button type="button" data-pas="1" aria-label="Vidéos suivantes">{FL}</button></div>
    </div>
    <div class="avance" aria-hidden="true"><u></u></div>
    <div class="defile" tabindex="0" role="region" aria-label="{len(VIDS)} vidéos d'Isaxio Lab">{vids}
    </div>
    <a class="btn clair" data-m href="https://www.instagram.com/isaxio.lab/" target="_blank" rel="noopener" data-umami-event="accueil-instagram-videos">Voir toutes les vidéos sur Instagram {FL}</a>
  </section>
{V.temoignages(K.TEMOINS, mini=1, titre="Ils ont suivi [le cours]")}
  <section class="page bloc" id="questions" data-bloc>
    {V.etiquette("Tes questions")}
    <h2 class="t2" data-m style="margin-bottom:clamp(20px,3vw,36px)">Avant de <mark class="sl">te lancer</mark></h2>
    <div class="faq">{faq_acc}</div>
  </section>
{V.cloture("Dans un an, tu seras content [d'avoir commencé aujourd'hui].", K.T("Une heure en visio, en petit groupe. Tu repars en sachant t'en servir seul."), CTA("cloture") + BTN_QUIZ.format("cloture"), ident="contact",
    plus=V.report(K.typo) + f'<p class="petit" data-m>Une question{K.NBSP}? Écris-moi en privé à <a href="{K.ecrire(CFG, "Une question")}" data-umami-event="accueil-email">{CFG["EMAIL"]}</a>.</p>')}
</main>
{V.barre_mobile(f'<span data-prochain-court>{V.court(DATES[0]) if DATES else ""}</span>, 12{K.NBSP}h, en visio' + (f' · {K.T(_pc)}' if _pc else ''), (f"{_LIEN_C}?client_reference_id=mercredi-{_ISO0}" if _LIEN_C and _D0 else "ia-au-quotidien/#resa"), "Je réserve", "accueil-barre").replace('class="btn rouge"', f'class="btn rouge" data-resa-date="{_ISO0}"', 1)}
''' + pied("") + '<script src="lab.js"></script>\n<script src="catalogue.js"></script>\n</body>\n</html>\n'
open(R + '/index.html', 'w', encoding='utf-8').write(accueil)
corps = re.sub(r'<style>.*?</style>|<script.*?</script>', '', accueil, flags=re.S)
print('accueil', len(accueil), 'tiret long:', corps.count('—'), 'point-virgule:', len(re.findall(r';(?![^<]*>)', re.sub(r'&[a-z#0-9]+;', '', corps))))

# ───────────────────────── page du cours (écrite à la main) : seuls les emplacements de la garantie et des places sont remplis ici
def emplacement(doc, nom, contenu):
    return re.sub(r'<!--' + nom + r'-->.*?<!--/' + nom + r'-->', lambda m: f'<!--{nom}-->{contenu}<!--/{nom}-->', doc, flags=re.S)
ICO_G = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + V.LUCIDE["shield-check"] + '</svg>'
cours = open(R + '/ia-au-quotidien/index.html', encoding='utf-8').read()
G = V.GARANTIE.replace(" €", "&#8239;€")
cours = emplacement(cours, "garantie", f'<p class="garantie">{ICO_G}<span><b>Satisfait ou remboursé.</b> {G}</span></p>' if CFG.get("GARANTIE") else "")
cours = emplacement(cours, "faq-garantie", f'<details><summary>Et si le cours ne me plaît pas ?</summary><p>Satisfait ou remboursé. {G}</p></details>' if CFG.get("GARANTIE") else "")
cours = emplacement(cours, "places", f'<p class="info"><b>{int(CFG["PLACES_PAR_MERCREDI"])} places par mercredi</b></p>' if CFG.get("PLACES_PAR_MERCREDI") else "")
# §7 du brief du 22/12/2026 : même preuve que partout, bio de coach, et « Voir le programme » en bouton secondaire
cours = cours.replace("Renaud Bertrand · 12 ans dans la tech", "Renaud Bertrand · 15 ans de projets digitaux")
cours = re.sub(r'<p class="role">[^<]*</p>', '<p class="role">Coach IA · 15 ans de projets digitaux</p>', cours)
BIO = ("J'ai passé 15 ans à piloter de grands projets digitaux, chez Accenture puis pour Groupe M6. Aujourd'hui, l'IA fait partie de mon quotidien, "
       "et je conçois Axio, un assistant IA pour les petites entreprises. Mon objectif : qu'à la fin de l'heure, tu saches t'en servir seul.")
cours = re.sub(r'(<div class="prof">.*?<p class="txt">)[^<]*(</p>\s*)<ul>.*?</ul>', lambda m: m.group(1) + BIO.replace(" :", "&nbsp;:") + m.group(2) +
               '<ul>\n        <li>J\'explique l\'IA en vidéo, sans peur ni jargon, sur Instagram</li>\n      </ul>', cours, count=1, flags=re.S)
cours = emplacement(cours, "programme", '<p class="voir-prog"><a href="../programme/" data-umami-event="ia-quotidien-programme">Voir le programme 4 semaines <span aria-hidden="true">→</span></a></p>')
# bascule du prix : le jour où le nouveau lien Stripe du cours est dans offres.json (lien_stripe), il remplace l'ancien et le prix suit
_c = _P["cours-mercredi"]
if _c.get("lien_stripe"):
    cours = re.sub(r"var LIEN_STRIPE='[^']*'", "var LIEN_STRIPE='" + _c["lien_stripe"] + "'", cours)
    cours = re.sub(r"(Réserver · |<b>)\d+&#8239;€", lambda m: m.group(1) + str(_c["prix"]) + "&#8239;€", cours)
    cours = re.sub(r"(Pour les débutants\. )\d+&nbsp;€", lambda m: m.group(1) + str(_c["prix"]) + "&nbsp;€", cours)
# la méthode, et la règle des 48 h sous le bouton de réservation (brief du 26/12/2026) : textes de methode.json et des CGV
cours = emplacement(cours, "methode", f'<p class="lab">{K.T(V.METHODE["nom"])}</p><ol>' + "".join(f'<li><b>{K.T(x["nom"])}</b> {K.T(x["t"])}</li>' for x in V.METHODE["reflexes"]) + "</ol>")
cours = emplacement(cours, "report", f'<p class="report">{K.T(V.REPORT)}</p>')
# /confidentialite/ renvoie vers la partie données personnelles des mentions légales : une ancre, sans toucher au texte
_ml = R + '/ia-au-quotidien/mentions-legales/index.html'
_m = open(_ml, encoding='utf-8').read()
if 'id="donnees"' not in _m:
    _m2 = re.sub(r'<h2>(Données personnelles)</h2>', r'<h2 id="donnees">\1</h2>', _m, count=1)
    if _m2 != _m:
        open(_ml, 'w', encoding='utf-8').write(_m2)
# PROCHAIN_COURS (config.json) : aucun mercredi avant cette date dans le calendrier de la page du cours
_debut = CFG.get("PROCHAIN_COURS") or ""
if "var PREMIER_COURS=" not in cours:
    cours = cours.replace("var LIMITE_JOUR_MEME=", "var PREMIER_COURS='';\n  var LIMITE_JOUR_MEME=", 1)
    cours = cours.replace("if(DATES_FERMEES.indexOf(iso(d))<0)dates.push", "if(DATES_FERMEES.indexOf(iso(d))<0&&iso(d)>=PREMIER_COURS)dates.push", 1)
# « Tu hésites encore ? » : quiz ou lettre, juste avant le pied de page (brief du 24/12/2026)
cours = emplacement(cours, "hesite", f'<p class="hesite">Tu hésites encore&nbsp;? <a href="../quiz/" data-umami-event="ia-quotidien-quiz">Fais ton diagnostic IA gratuit (2&nbsp;min)</a>, <a href="../kits/" data-umami-event="ia-quotidien-kits">avance seul avec un kit</a> ou <a href="{K.KT.LAB_LETTRE}cours" target="_blank" rel="noopener" data-umami-event="ia-quotidien-lettre">reçois la lettre du jeudi</a>.</p>')
cours = re.sub(r"var PREMIER_COURS='[^']*';", f"var PREMIER_COURS='{_debut}';", cours)
open(R + '/ia-au-quotidien/index.html', 'w', encoding='utf-8').write(cours)

# ───────────────────────── pages du catalogue (offres, gratuit, quiz, kits, anciennes adresses)
PAGES, PUBLIEES = K.fabrique(R, dict(haut=haut, tete=tete, pied=pied, FL=FL))
for nom, s in PAGES.items():
    corps = re.sub(r'<style>.*?</style>|<script.*?</script>', '', s, flags=re.S)
    print(nom, len(s), 'tiret long:', corps.count('—'), 'point-virgule:', len(re.findall(r';(?![^<]*>)', re.sub(r'&[a-z#0-9]+;', '', corps))))
print('plan du site :', ' '.join(PUBLIEES))
