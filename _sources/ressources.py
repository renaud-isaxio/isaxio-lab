#!/usr/bin/env python3
"""Gabarits HTML des PDF, carrousels et images de partage (charte papier). Rendu ensuite par rendu.mjs.
Usage : python3 _sources/ressources.py .   puis   node _sources/rendu.mjs ."""
import json, os, re, sys, html as H
import catalogue as K
R = sys.argv[1]
OFFRES, CFG, QUIZ, PRIX = K.charge(R)
T = K.T
os.makedirs(R + '/_fabrique', exist_ok=True)
os.makedirs(R + '/media/ressources', exist_ok=True)
LOGO = '../media/isaxio-logo-fonce-fond-clair.svg'
POLICES = '''<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,700..900;1,6..96,600..800&display=block">
<style>
@font-face{font-family:'Archivo';src:url('../media/Archivo-latin.woff2') format('woff2');font-weight:100 900;font-stretch:62% 125%}
@font-face{font-family:'Archivo';src:url('../media/Archivo-latin-ext.woff2') format('woff2');font-weight:100 900;font-stretch:62% 125%;unicode-range:U+100-2BA,U+1E00-1E9F,U+2000-206F}
:root{--ink:#17130f;--red:#e0392d;--red2:#b82a20;--paper:#ebe7de;--card:#f6f3ec;--g1:#6b655e;--g3:#d3cdc1;--sans:'Archivo',system-ui,sans-serif;--serif:'Bodoni Moda','Didot',Georgia,serif}
*{box-sizing:border-box;margin:0}
body{font-family:var(--sans);color:var(--ink);-webkit-font-smoothing:antialiased}
.gros{font-family:var(--serif);font-weight:800;color:var(--red);line-height:.8;letter-spacing:-.02em}
</style>'''
A4 = '''<style>
@page{size:A4;margin:0}
html,body{width:210mm;background:#fff}
.feuille{width:210mm;height:297mm;padding:15mm 17mm 13mm;display:flex;flex-direction:column;overflow:hidden}
.haut{border-top:2.2mm solid var(--ink);padding-top:1.6mm}
.haut div{border-top:.6mm solid var(--ink);padding:3mm 0 0;display:flex;justify-content:space-between;font-weight:800;font-stretch:88%;text-transform:uppercase;letter-spacing:.09em;font-size:10.5pt}
.haut b{color:var(--red2);font-weight:800}
h1{font-weight:880;font-stretch:76%;text-transform:uppercase;line-height:.92;letter-spacing:-.015em;font-size:36pt;margin-top:9mm;text-wrap:balance}
h1 em{display:block;font-family:var(--serif);font-style:italic;font-weight:700;color:var(--red);text-transform:none;letter-spacing:-.01em;font-size:.62em;line-height:1.05;margin-top:.12em}
.intro{font-size:13pt;line-height:1.42;font-weight:520;margin-top:6mm}
ol{list-style:none;padding:0;margin-top:7mm}
ol li{display:grid;grid-template-columns:17mm 1fr;gap:3mm;align-items:start;padding:4.6mm 0;border-top:.6mm solid var(--ink)}
ol li:last-child{border-bottom:.6mm solid var(--ink)}
ol .gros{font-size:36pt;padding-top:1mm}
ol b{display:block;font-weight:800;font-stretch:88%;font-size:17pt;line-height:1.1;letter-spacing:-.01em}
ol p{margin-top:1.6mm;font-size:12.5pt;line-height:1.42;font-weight:500}
.apres{margin-top:6mm;font-size:13pt;line-height:1.42;font-weight:650}
.bas{margin-top:auto;border-top:.6mm solid var(--ink);padding-top:3.4mm;display:flex;justify-content:space-between;align-items:center;gap:6mm;font-size:12pt;font-weight:700;line-height:1.25}
.bas img{height:5.4mm}
.prefs{margin-top:6mm}
.prefs p{font-size:12.5pt;line-height:1.3;font-weight:520;padding:1.5mm 0}
.prefs p b{font-weight:850;font-stretch:88%}
.rub2{font-weight:800;font-stretch:88%;text-transform:uppercase;letter-spacing:.09em;font-size:10.5pt;color:var(--red2);margin-top:7mm}
.dix{margin-top:2.6mm}
.dix li{grid-template-columns:15mm 1fr;padding:2.7mm 0;align-items:center}
.dix .gros{font-size:24pt;padding:0 0 1.2mm}
.dix b{font-size:15.5pt}
</style>'''

def page_a4(titre, corps):
    return f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>{T(titre)}</title>{POLICES}{A4}</head><body><div class="feuille"><div class="haut"><div><b>Isaxio Lab</b><span>lab.isaxio.com</span></div></div>{corps}</div></body></html>'

travaux = []
def ecris(nom, doc):
    open(f'{R}/_fabrique/{nom}.html', 'w', encoding='utf-8').write(doc)

# ── les trois checklists : A4 + carrousel de 5 images 1080 × 1350
DIAPO = '''<style>
html,body{width:1080px}
.d{width:1080px;height:1350px;background:var(--paper);padding:58px 70px 56px;display:flex;flex-direction:column;position:relative;overflow:hidden}
.d::before{content:"";position:absolute;inset:0;opacity:.4;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='260' height='260'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 .35 0 0 0 0 .33 0 0 0 0 .3 0 0 0 .22 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
.d>*{position:relative}
.haut{border-top:10px solid var(--ink);padding-top:8px}
.haut div{border-top:3px solid var(--ink);padding-top:16px;display:flex;justify-content:space-between;font-weight:800;font-stretch:88%;text-transform:uppercase;letter-spacing:.09em;font-size:24px}
.haut b{color:var(--red)}
.titre{font-weight:880;font-stretch:76%;text-transform:uppercase;line-height:.9;letter-spacing:-.02em;font-size:128px;margin-top:auto;text-wrap:balance}
.titre.long{font-size:108px}
.intro{font-size:38px;line-height:1.3;font-weight:560;margin-top:34px}
.pt{border-top:3px solid var(--ink);padding:34px 0 30px;display:grid;grid-template-columns:150px 1fr;gap:10px;align-items:start}
.pt .gros{font-size:190px;padding-top:14px}
.pt b{display:block;font-weight:850;font-stretch:82%;font-size:66px;line-height:1;letter-spacing:-.015em;text-wrap:balance}
.pt p{margin-top:20px;font-size:38px;line-height:1.3;font-weight:540}
.seul .pt b{font-size:98px}.seul .pt p{font-size:50px;margin-top:32px}
.corps{margin:auto 0;display:grid}
.corps .pt:last-child{border-bottom:3px solid var(--ink)}
.bas{border-top:3px solid var(--ink);padding-top:18px;display:flex;justify-content:space-between;align-items:center;font-size:26px;font-weight:750;margin-top:auto}
.bas img{height:30px}
.bas i{font-style:normal;color:var(--red);font-weight:850;font-stretch:88%;text-transform:uppercase;letter-spacing:.08em}
.fin{margin:auto 0}
.fin .petit{font-weight:800;font-stretch:88%;text-transform:uppercase;letter-spacing:.09em;font-size:30px;color:var(--red)}
.fin .gros-t{font-weight:880;font-stretch:76%;text-transform:uppercase;line-height:.9;letter-spacing:-.02em;font-size:132px;margin-top:22px;text-wrap:balance}
.fin .apres{font-size:42px;line-height:1.28;font-weight:620;margin-bottom:54px;padding-bottom:50px;border-bottom:3px solid var(--ink)}
.fin .ou{font-size:38px;font-weight:620;line-height:1.3;margin-top:44px}
.fin .ou b{font-weight:850}
</style>'''
def diapo(k, total, corps, cls=''):
    suite = '<i>Glisse →</i>' if k < total else f'<img src="{LOGO}" alt="Isaxio">'
    return f'<div class="d {cls}"><div class="haut"><div><b>Isaxio Lab</b><span>{k} / {total}</span></div></div>{corps}<div class="bas"><span>lab.isaxio.com</span>{suite}</div></div>'

for o in OFFRES:
    c = o.get('checklist')
    if not c: continue
    pts = ''.join(f'<li><span class="gros">{k}</span><div><b>{T(p["t"])}</b><p>{T(p["d"])}</p></div></li>' for k, p in enumerate(c['points'], 1))
    intro = f'<p class="intro">{T(c["intro"])}</p>' if c['intro'] else ''
    apres = f'<p class="apres">{T(c["apres"])}</p>' if c['apres'] else ''
    ecris(o['fichier'], page_a4(c['titre'], f'<h1>{T(c["titre"])}</h1>{intro}<ol>{pts}</ol>{apres}<div class="bas"><span>{T(c["pied"])}</span><img src="{LOGO}" alt="Isaxio"></div>'))
    travaux.append(dict(html=o['fichier'], out=o['fichier'] + '.pdf', type='pdf'))
    def pt(k):
        p = c['points'][k - 1]
        return f'<div class="pt"><span class="gros">{k}</span><div><b>{T(p["t"])}</b><p>{T(p["d"])}</p></div></div>'
    groupes = [[1], [2], [3]] if len(c['points']) == 3 else [[1, 2], [3, 4], [5]]
    d = [diapo(1, 5, f'<h2 class="titre{" long" if len(c["titre"]) > 46 else ""}">{T(c["titre"])}</h2>{intro}', 'couv')]
    for i, g in enumerate(groupes, 2):
        d.append(diapo(i, 5, '<div class="corps">' + ''.join(pt(k) for k in g) + '</div>', 'seul' if len(g) == 1 else ''))
    fin_apres = f'<p class="apres">{T(c["apres"])}</p>' if c['apres'] else ''
    d.append(diapo(5, 5, f'<div class="fin">{fin_apres}<p class="petit">À retenir</p><p class="gros-t">{T(c["retenir"])}</p><p class="ou">La fiche à imprimer{K.NBSP}: <b>lab.isaxio.com/gratuit</b></p></div>'))
    ecris(o['fichier'] + '-carrousel', f'<!doctype html><html lang="fr"><head><meta charset="utf-8">{POLICES}{DIAPO}</head><body>{"".join(d)}</body></html>')
    travaux.append(dict(html=o['fichier'] + '-carrousel', out=o['fichier'] + '-carrousel-{n}.png', type='elements', selecteur='.d', w=1080, h=1350, copie=True))

# ── images de partage du quiz
PROFIL = DIAPO + '''<style>
.je{font-family:var(--serif);font-style:italic;font-weight:700;color:var(--red);font-size:96px;line-height:1;margin-top:auto}
.nom{font-weight:880;font-stretch:72%;text-transform:uppercase;line-height:.98;letter-spacing:-.02em;font-size:220px;margin-top:16px}
.face{font-weight:850;font-stretch:84%;font-size:84px;line-height:1;margin-top:26px}
.et{margin-top:70px;margin-bottom:auto;font-size:40px;font-weight:620;line-height:1.3;border-top:3px solid var(--ink);padding-top:30px}
.et b{font-weight:850}
.tampon{position:absolute!important;right:64px;top:210px;font-weight:900;font-stretch:76%;text-transform:uppercase;line-height:.86;color:var(--red);border:9px solid var(--red);border-radius:20px;padding:.14em .2em .08em;transform:rotate(7deg);font-size:76px;background:rgba(246,243,236,.6)}
</style>'''
for lettre, p in QUIZ['profils'].items():
    nom = p['nom']
    corps = f'<p class="tampon">Quiz</p><p class="je">Je suis</p><p class="nom">{T(nom)}</p><p class="face">face à l\'IA.</p><p class="et">Et toi{K.NBSP}? 8 questions, 2{K.NBSP}minutes{K.NBSP}: <b>lab.isaxio.com/quiz</b></p>'
    doc = f'<div class="d"><div class="haut"><div><b>Isaxio Lab</b><span>Le quiz</span></div></div>{corps}<div class="bas"><span>Quel est ton profil face à l\'IA{K.NBSP}?</span><img src="{LOGO}" alt="Isaxio"></div></div>'
    ecris('quiz-profil-' + p['cle'], f'<!doctype html><html lang="fr"><head><meta charset="utf-8">{POLICES}{PROFIL}</head><body>{doc}</body></html>')
    travaux.append(dict(html='quiz-profil-' + p['cle'], out=f'quiz-profil-{p["cle"]}.png', type='png', w=1080, h=1350))

# ── fiche complète de chaque profil du quiz (A4, envoyée sur demande)
FICHE = '''<style>
.fp h1{font-size:31pt;margin-top:5mm}
.fp .intro{font-size:12pt;margin-top:3mm}
.fp .rub2{margin-top:4.2mm}
.fp ol{margin-top:2mm}
.fp ol li{grid-template-columns:11mm 1fr;padding:1.9mm 0;align-items:baseline}
.fp ol .gros{font-size:19pt;padding:0}
.fp ol p{margin:0;font-size:11pt;line-height:1.32;font-weight:520}
.fp .jours li{grid-template-columns:19mm 1fr}
.fp .jours .j{font-weight:800;font-stretch:88%;text-transform:uppercase;letter-spacing:.07em;font-size:9.5pt;color:var(--red2)}
.fp .deux{display:grid;grid-template-columns:1fr 1fr;gap:8mm}
.fp .action{border-top:.6mm solid var(--ink);border-bottom:.6mm solid var(--ink);padding:2.6mm 0;margin-top:2mm;font-weight:700;font-size:12pt;line-height:1.35}
.fp .off{border-top:.6mm solid var(--ink);padding-top:2mm;margin-top:1.6mm;font-size:10.5pt;line-height:1.3}
.fp .off b{display:block;font-weight:820;font-stretch:88%;font-size:12.5pt}
.fp .off span{color:var(--g1);font-weight:600}
</style>'''
NOMS_OFFRES = {o['id']: o for o in OFFRES}

def ligne_offre(i):
    o = NOMS_OFFRES[i]
    url = 'lab.isaxio.com' + o['page'].split('#')[0]
    tag = 'Pour ton entreprise' if o['couloir'] == 'entreprise' else 'Pour toi'
    return f'<div class="off"><b>{T(o["nom_carte"])}</b>{T(o["promesse"])} <span>{url}</span></div>'

for lettre, p in QUIZ['profils'].items():
    conseils = ''.join(f'<li><span class="gros">{k}</span><p>{T(c)}</p></li>' for k, c in enumerate(p['conseils'], 1))
    jours = ''.join(f'<li><span class="j">Jour {k}</span><p>{T(c)}</p></li>' for k, c in enumerate(p['semaine'], 1))
    ids = [i for i in p['offres']['toi'] if NOMS_OFFRES[i]['statut'] == 'live'][:1]
    ids.append('programme' if ids[0] != 'programme' else 'coaching')   # la suite logique du tunnel
    ids.append(p['offres']['entreprise'][0])
    corps = (f'<div class="fp"><h1>Ta fiche complète<em>{T(p["nom"])} face à l\'IA</em></h1>'
             f'<p class="intro">{T(p["texte"])}</p>'
             f'<p class="rub2">{T(p["conseils_titre"])}</p><ol>{conseils}</ol>'
             f'<p class="rub2">Ta première semaine, dix minutes par jour</p><ol class="jours">{jours}</ol>'
             f'<div class="deux"><div><p class="rub2">Ta première action cette semaine</p><p class="action">{T(p["action"])}</p></div>'
             f'<div><p class="rub2">Pour continuer</p>{"".join(ligne_offre(i) for i in ids)}</div></div></div>'
             f'<div class="bas"><span>Une question{K.NBSP}? Écris-moi en privé{K.NBSP}: renaud@isaxio.com</span><img src="{LOGO}" alt="Isaxio"></div>')
    ecris('fiche-profil-' + p['cle'], page_a4(f"Ta fiche complète · {p['nom']} face à l'IA", FICHE + corps))
    travaux.append(dict(html='fiche-profil-' + p['cle'], out=f'fiche-profil-{p["cle"]}.pdf', type='pdf'))
    travaux.append(dict(html='fiche-profil-' + p['cle'], out=f'fiche-profil-{p["cle"]}-apercu.png', type='png', w=794, h=1123))

# ── modèle de charte IA d'équipe (R9, en brouillon : fichier prêt, non lié)
cm = NOMS_OFFRES['charte-modele']
CHARTE = '<style>.ch ol li{padding:3mm 0}.ch .ecrire{height:15mm;margin-top:2mm;background:repeating-linear-gradient(transparent 0 6.6mm,#c9c2b6 6.6mm 6.9mm)}.ch .gros{font-size:26pt}.ch b{font-size:14.5pt}</style>'
cases = ''.join(f'<li><span class="gros">{k}</span><div><b>{T(m)}</b><div class="ecrire"></div></div></li>' for k, m in enumerate(cm['modele'], 1))
ecris('charte-ia-equipe-modele', page_a4("Modèle de charte IA d'équipe", CHARTE
    + f'<div class="ch"><h1>Notre charte IA<em>À remplir ensemble, en équipe</em></h1><p class="intro">{T(cm["promesse"])} Six réponses, à relire tous les six mois.</p><ol>{cases}</ol></div>'
    + f'<div class="bas"><span>Modèle offert par Isaxio Lab · lab.isaxio.com</span><img src="{LOGO}" alt="Isaxio"></div>'))
travaux.append(dict(html='charte-ia-equipe-modele', out='charte-ia-equipe-modele.pdf', type='pdf'))

# ── image de partage de l'accueil (1200 × 630), le titre du hero aux couleurs du site
PARTAGE = '''<style>
html,body{width:1200px;height:630px}
.p{width:1200px;height:630px;background:var(--ink);color:var(--paper);padding:58px 72px 50px;display:flex;flex-direction:column;position:relative;overflow:hidden}
.etq{font-family:ui-monospace,'SF Mono',Menlo,monospace;font-size:21px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#ff9d91}
h1{font-weight:880;font-stretch:76%;text-transform:uppercase;line-height:.9;letter-spacing:-.02em;font-size:98px;margin-top:30px}
mark{white-space:nowrap;background:linear-gradient(transparent 8%,#f2b7aa 8%,#f2b7aa 92%,transparent 92%);color:var(--ink);padding:0 .06em;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.bas{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;font-size:26px;font-weight:700;border-top:3px solid var(--paper);padding-top:18px}
.bas b{font-family:var(--serif);font-style:italic;font-weight:700;color:#ff9d91;font-size:34px}
</style>'''
ecris('partage-lab', f'<!doctype html><html lang="fr"><head><meta charset="utf-8">{POLICES}{PARTAGE}</head><body><div class="p"><p class="etq">Coaching IA · cours, programme et coaching</p><h1>Ne passe pas à côté de l\'IA. <mark>Prends-la en main.</mark></h1><div class="bas"><span>Sans peur ni jargon · le mercredi midi, en visio</span><b>Isaxio Lab · lab.isaxio.com</b></div></div></body></html>')
travaux.append(dict(html='partage-lab', out='../partage-lab.jpg', type='jpg', w=1200, h=630))

# ── le guide « L'IA après 60 ans » : gros caractères, à partir des fiches déjà offertes du kit 50 tâches et de la checklist voix clonée
FAM = json.load(open(R + '/_content/famille.json', encoding='utf-8'))['guide']
FICHES = {f['n']: f for f in json.load(open(R + '/_content/kit-taches.json', encoding='utf-8'))['offertes']}
VOIX = next(o for o in OFFRES if o['id'] == 'checklist-voix')['checklist']
GUIDE = """<style>
@page{size:A4}
html,body{background:#fff}
body{font-size:17pt;line-height:1.45;font-weight:500}
section{break-before:page}section:first-of-type{break-before:auto}
h1{font-weight:880;font-stretch:76%;text-transform:uppercase;line-height:.95;font-size:56pt;margin-top:34mm;text-wrap:balance}
h1 em{display:block;font-family:var(--serif);font-style:italic;font-weight:700;color:var(--red);text-transform:none}
h2{font-weight:880;font-stretch:76%;text-transform:uppercase;line-height:1;font-size:31pt;text-wrap:balance;border-top:2.2mm solid var(--ink);padding-top:5mm}
h3{font-weight:800;font-stretch:88%;font-size:20pt;line-height:1.2;color:var(--red2);margin-top:5mm;break-after:avoid}
p{margin-top:4mm;orphans:3;widows:3}.gd{font-size:20pt;line-height:1.3;font-weight:600;margin-top:6mm}
.nb{white-space:nowrap}.dem{white-space:pre-line;border:.8mm solid var(--ink);border-radius:3mm;background:var(--card);padding:4mm 6mm;margin-top:3mm;font-size:15pt;line-height:1.33;box-decoration-break:clone;-webkit-box-decoration-break:clone}
ol{padding:0;list-style:none;margin-top:5mm}ol li{border-top:.6mm solid var(--ink);padding:3.6mm 0;break-inside:avoid;display:grid;grid-template-columns:16mm 1fr}
ol .gros{font-size:36pt;padding-top:1mm}ol b{font-size:20pt;line-height:1.2}ol p{margin-top:1.5mm}
.fin{border-top:.6mm solid var(--ink);margin-top:9mm;padding-top:5mm;font-weight:700}
</style>"""
def points(l): return '<ol>' + ''.join(f'<li><span class="gros">{i}</span><div><b>{T(a)}</b><p>{T(b)}</p></div></li>' for i, (a, b) in enumerate(l, 1)) + '</ol>'
maj = lambda t: t[0].upper() + t[1:]
corps = f"""<section><h1>L'IA après 60 ans <em>à ton rythme</em></h1><p class="gd">{T("Trois réflexes, trois situations de tous les jours, et cinq gestes contre les faux appels.")}</p>
<p>{T("Tu peux lire ce guide seul, ou avec quelqu'un de ta famille. Imprime-le si c'est plus confortable.")}</p><p class="fin">Isaxio Lab · lab.isaxio.com/famille</p></section>
<section><h2>Avant de commencer</h2><p>{T("Un assistant IA est un programme à qui tu écris, ou à qui tu parles, comme à une personne. Il répond en français. Il peut aussi se tromper avec beaucoup d'assurance.")}</p>
<p>{T("ChatGPT, Claude et Gemini existent en version gratuite. Un seul suffit pour commencer.")}</p><h3>Les 3 réflexes</h3>{points([("Demander", "Tu expliques ta situation avec tes mots, et tu dis ce que tu veux obtenir."), ("Vérifier", "Tu relis les dates, les montants et les noms sur le vrai document. C'est toi qui décides."), ("Protéger", "Tu ne donnes ni mot de passe, ni code, ni numéro de carte ou de sécurité sociale.")])}</section>"""
for n in FAM['fiches']:
    f = FICHES[n]
    corps += (f'<section><h2>{T(f["t"]).replace("rendez-vous", '<span class="nb">rendez-vous</span>')}</h2><p class="gd">{T(f["accroche"])}</p><h3>Ce que tu donnes</h3><p>{T(maj(f["donne"]))}</p><h3>{T("Ce que tu demandes")}</h3><p>{T("Recopie ce texte, et remplace ce qui est entre crochets.")}</p>'
              + ''.join(f'<div class="dem">{H.escape(d["prompt"], quote=False)}</div>' for d in f['demander'])
              + f'<h3>Ce que tu vérifies</h3><p>{T(maj(f["verifier"]))}</p><h3>Ce que tu protèges</h3><p>{T(maj(f["proteger"]))}</p></section>')
corps += f'<section><h2>{T(VOIX["titre"])}</h2><p>{T(VOIX["intro"])}</p>{points([(p["t"], p["d"]) for p in VOIX["points"]])}</section>'
ecris(FAM['fichier'], f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>L\'IA après 60 ans · Isaxio Lab</title>{POLICES}{GUIDE}</head><body>{corps}</body></html>')
travaux.append(dict(html=FAM['fichier'], out=FAM['fichier'] + '.pdf', type='pdf', marges=dict(top='12mm', right='18mm', bottom='12mm', left='18mm')))

json.dump(travaux, open(R + '/_fabrique/travaux.json', 'w'), indent=1)
print(len(travaux), 'travaux prêts dans _fabrique/')
