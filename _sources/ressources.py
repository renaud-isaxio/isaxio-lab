#!/usr/bin/env python3
"""Gabarits HTML des PDF, carrousels et images de partage (charte papier). Rendu ensuite par rendu.mjs.
Usage : python3 _sources/ressources.py .   puis   node _sources/rendu.mjs ."""
import json, os, re, sys, html as H
import catalogue as K
R = sys.argv[1]
OFFRES, CFG, QUIZ, PRIX = K.charge(R)
T = K.T
src = open(R + '/.manifeste-source.html', encoding='utf-8').read() if os.path.exists(R + '/.manifeste-source.html') else open(R + '/manifeste/index.html', encoding='utf-8').read()
man = open(R + '/manifeste/index.html', encoding='utf-8').read()
REGLES = [H.unescape(re.sub('<.*?>', '', t)).strip() for _, t in re.findall(r'id="regle-(\d+)".*?<h3[^>]*>(.*?)</h3>', man, re.S)]
REGLES = [re.sub(r'\s+', ' ', r) for r in REGLES]
PREFS = re.findall(r'<div class="pf" data-m><b>(.*?)</b><span>(.*?)</span>', man)
assert len(REGLES) == 10 and len(PREFS) == 4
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

# ── les 10 règles : A4 + carré 1080
prefs = ''.join(f'<p><b>{T(a)}</b>, {T(b)}</p>' for a, b in PREFS)
dix = ''.join(f'<li><span class="gros">{n:02d}</span><b>{T(r)}</b></li>' for n, r in enumerate(REGLES, 1))
SIGNE = "Écrit par une IA, signé par deux humains · Renaud Bertrand et Karim Brixi · lab.isaxio.com"
ecris('10-regles', page_a4("Le manifeste Isaxio Lab · 10 règles pour vivre avec l'IA", f'''
<h1>Le manifeste Isaxio Lab<em>10 règles pour vivre avec l'IA</em></h1>
<p class="rub2">Ce qu'on préfère</p><div class="prefs">{prefs}</div>
<p class="rub2">Les dix règles</p><ol class="dix">{dix}</ol>
<div class="bas"><span>{T(SIGNE)}</span><img src="{LOGO}" alt="Isaxio"></div>'''))
travaux += [dict(html='10-regles', out='10-regles-isaxio-lab.pdf', type='pdf'),
            dict(html='10-regles', out='10-regles-isaxio-lab-apercu.png', type='png', w=794, h=1123, echelle=1.5617)]
CARRE = '''<style>
html,body{width:1080px;height:1080px}
.c{width:1080px;height:1080px;background:var(--paper);padding:54px 64px 48px;display:flex;flex-direction:column;position:relative;overflow:hidden}
.c::before{content:"";position:absolute;inset:0;opacity:.4;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='260' height='260'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 .35 0 0 0 0 .33 0 0 0 0 .3 0 0 0 .22 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
.c>*{position:relative}
.haut{border-top:9px solid var(--ink);padding-top:7px}
.haut div{border-top:3px solid var(--ink);padding-top:14px;display:flex;justify-content:space-between;font-weight:800;font-stretch:88%;text-transform:uppercase;letter-spacing:.09em;font-size:22px}
.haut b{color:var(--red)}
h1{font-weight:880;font-stretch:76%;text-transform:uppercase;line-height:.88;letter-spacing:-.02em;font-size:92px;margin-top:30px}
h1 em{display:inline;font-family:var(--serif);font-style:italic;font-weight:700;color:var(--red);text-transform:none;letter-spacing:-.01em;font-size:.62em;margin-left:.2em}
ol{list-style:none;padding:0;margin-top:26px}
ol li{display:grid;grid-template-columns:86px 1fr;align-items:center;padding:14px 0 11px;border-top:3px solid var(--ink)}
ol li:last-child{border-bottom:3px solid var(--ink)}
ol .gros{font-size:46px;padding-bottom:6px}
ol b{font-weight:800;font-stretch:88%;font-size:35px;line-height:1.05;letter-spacing:-.01em}
.bas{margin-top:auto;font-size:22px;font-weight:700;display:flex;justify-content:space-between;align-items:center}
.bas img{height:26px}
</style>'''
ecris('10-regles-1080', f'<!doctype html><html lang="fr"><head><meta charset="utf-8">{POLICES}{CARRE}</head><body><div class="c"><div class="haut"><div><b>Isaxio Lab</b><span>Le manifeste</span></div></div><h1>10 règles<em>pour vivre avec l\'IA</em></h1><ol>{dix}</ol><div class="bas"><span>Écrit par une IA, signé par deux humains · lab.isaxio.com</span><img src="{LOGO}" alt="Isaxio"></div></div></body></html>')
travaux.append(dict(html='10-regles-1080', out='10-regles-isaxio-lab-1080.png', type='png', w=1080, h=1080))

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
.fin .regle{font-weight:880;font-stretch:76%;text-transform:uppercase;line-height:.9;letter-spacing:-.02em;font-size:132px;margin-top:22px;text-wrap:balance}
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
    n = o['regles'][0]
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
    regle = REGLES[n - 1]
    fin_apres = f'<p class="apres">{T(c["apres"])}</p>' if c['apres'] else ''
    d.append(diapo(5, 5, f'<div class="fin">{fin_apres}<p class="petit">Règle n°{n} du manifeste Isaxio Lab</p><p class="regle">{T(regle)}</p><p class="ou">La fiche à imprimer{K.NBSP}: <b>lab.isaxio.com/gratuit</b></p></div>'))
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

# ── fiche complète de chaque profil du quiz (A4, envoyée sur demande avec les 10 règles)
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
.fp .regle{border-top:.6mm solid var(--ink);padding-top:2.4mm;margin-top:2mm;display:grid;grid-template-columns:12mm 1fr;align-items:baseline}
.fp .regle .gros{font-size:22pt}
.fp .regle b{font-weight:820;font-stretch:88%;font-size:12.5pt;line-height:1.2}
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
    regles = ''.join(f'<div class="regle"><span class="gros">{n:02d}</span><b>{T(REGLES[n - 1])}</b></div>' for n in p['regles'])
    ids = [i for i in p['offres']['toi'] if NOMS_OFFRES[i]['statut'] == 'live'][:2]
    ids.append('scan' if 'scan' in p['offres']['entreprise'] else p['offres']['entreprise'][0])
    corps = (f'<div class="fp"><h1>Ta fiche complète<em>{T(p["nom"])} face à l\'IA</em></h1>'
             f'<p class="intro">{T(p["texte"])}</p>'
             f'<p class="rub2">{T(p["conseils_titre"])}</p><ol>{conseils}</ol>'
             f'<p class="rub2">Ta première semaine, dix minutes par jour</p><ol class="jours">{jours}</ol>'
             f'<div class="deux"><div><p class="rub2">Les règles qui te parlent</p>{regles}</div>'
             f'<div><p class="rub2">Pour continuer</p>{"".join(ligne_offre(i) for i in ids)}</div></div></div>'
             f'<div class="bas"><span>Une question{K.NBSP}? Écris-moi en privé sur Instagram, @isaxio.lab</span><img src="{LOGO}" alt="Isaxio"></div>')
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

json.dump(travaux, open(R + '/_fabrique/travaux.json', 'w'), indent=1)
print(len(travaux), 'travaux prêts dans _fabrique/')
