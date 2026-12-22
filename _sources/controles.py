#!/usr/bin/env python3
"""Contrôles avant mise en ligne (brief du 20/12/2026, §6). Usage : python3 _sources/controles.py ."""
import json, os, re, subprocess, sys, html as H
R = sys.argv[1]; ko = 0
def dis(ok, t):
    global ko; ko += 0 if ok else 1; print('ok ' if ok else '⚠ KO', t)
fichiers = subprocess.run(['git', '-C', R, 'ls-files', '-co', '--exclude-standard'], capture_output=True, text=True).stdout.split('\n')
fichiers = [f for f in fichiers if f and os.path.exists(os.path.join(R, f))]
fichiers = [f for f in fichiers if not f.startswith('_archives/')]   # archives (le manifeste) : hors du site publié, non contrôlées
textes = [f for f in fichiers if re.search(r'\.(html|json|js|css|py|mjs|md|xml|svg|txt)$', f) or f == 'CNAME']
NOUVEAU = re.compile(r'^(index\.html|vente\.|(gratuit|regles|manifeste|quiz|kits|seance|coaching|programme|cercle|merci|cadeau|dirigeants|equipes|cohorte|soiree|boutique)/|_content/|catalogue\.|media/ressources/|sitemap)')
offres = json.load(open(R + '/_content/offres.json', encoding='utf-8'))['offres']
CFG = json.load(open(R + '/_content/config.json', encoding='utf-8'))
drafts = sorted({o['page'].split('#')[0] for o in offres if o['statut'] == 'draft' and o.get('page') and not o['page'].startswith('/gratuit')})
if not json.load(open(R + '/_content/config.json', encoding='utf-8')).get('BOUTIQUE_OUVERTE'): drafts = sorted(set(drafts) | {'/boutique/'})

def visible(s):
    s = re.sub(r'<(script|style|template)\b.*?</\1>', lambda m: m.group(0) if 'application/json' in m.group(0)[:80] or m.group(1) == 'template' else '', s, flags=re.S)
    return H.unescape(re.sub(r'<[^>]+>', ' ', s))

# 1. règle d'or des prix (brief du 22/12/2026) : un prix affiché = le prix du lien de paiement en place
sys.path.insert(0, os.path.join(R, '_sources'))
import catalogue as K
par_id = {o['id']: o for o in offres}
AFFICHES = {re.sub(r'\D', '', K.prix_texte(o)) for o in offres if o['statut'] != 'draft' and K.prix_texte(o)}
BOUTIQUE = {str(o['prix_interne']) for o in offres if o.get('type') == 'produit' and o.get('prix_interne')}
CERCLE = {re.sub(r'\D', '', x) for fo in par_id['cercle']['formules'] for x in re.findall(r'\d[\d  ]*\s?€', fo['prix'])}
PUBLICS = AFFICHES | CERCLE | {'0'}
pages_html = [f for f in textes if f.endswith('.html') and not f.startswith(('_', '.'))]
prix = {}
for f in pages_html:
    v = visible(open(os.path.join(R, f), encoding='utf-8').read())
    autorises = PUBLICS | (BOUTIQUE if f.startswith('boutique/') else set())
    v = re.sub(r'[\d   ]+\s*€ de ton temps', '', v)   # résultat du simulateur d'heures, pas un prix
    for m in re.finditer(r'(\d[\d   ]*(?:,\d+)?)\s*(?:€|euros?\b)', v):
        n = re.sub(r'\D', '', m.group(1).split(',')[0])
        if n not in autorises: prix.setdefault(f, set()).add(m.group(0).strip())
for f, v in sorted(prix.items()): print('   prix trouvé :', f, sorted(v))
dis(all(f.startswith(('ia-au-quotidien/cgv/', 'ia-au-quotidien/mentions-legales/')) for f in prix), f'règle d\'or : seuls les prix des liens en place sont affichés {sorted(AFFICHES)} € (+ Cercle {sorted(CERCLE)} en prix membre fondateur, + boutique en brouillon)')
for o in offres:
    if o['statut'] == 'draft' or not o.get('prix') or o.get('vers_scan'): continue
    if not o.get('lien_stripe') and str(o['prix']) not in AFFICHES:
        trouve = [f for f in pages_html if re.search(r'(?<![\d ])' + str(o['prix']) + r'\s*€', visible(open(os.path.join(R, f), encoding='utf-8').read()))]
        dis(not trouve, f'{o["id"]} : nouveau prix {o["prix"]} € absent du site tant que son lien Stripe manque' + (' → ' + ', '.join(trouve) if trouve else ''))
cours = open(R + '/ia-au-quotidien/index.html', encoding='utf-8').read()
c = par_id['cours-mercredi']
dis(f"{c['prix'] if c.get('lien_stripe') else c['prix_actuel_affiche']}&#8239;€" in cours and (c.get('lien_stripe') or 'buy.stripe.com/8x23cxfF4eJL9mG8Pz7wA00' in cours), 'page du cours : le prix affiché est celui de son lien Stripe')
internes = [str(v['prix']) for v in json.load(open(R + '/_content/prix-internes.json')).values() if isinstance(v, dict) and v.get('prix') and str(v['prix']) not in PUBLICS] if os.path.exists(R + '/_content/prix-internes.json') else []
fuites = []
for f in textes:
    if not NOUVEAU.match(f) or f.endswith('.svg') or f.startswith('_content/'): continue   # offres.json garde la future grille (prix, lien_stripe vide)
    s = visible(open(os.path.join(R, f), encoding='utf-8').read()) if f.endswith('.html') else open(os.path.join(R, f), encoding='utf-8').read()
    for n in set(internes) | {x[:-3] + ' ' + x[-3:] for x in internes if len(x) > 3}:
        if re.search(r'(?<![\d.,#x-])' + re.escape(n) + r'(?![\d%.]|px|vw|ms|\s?(?:h|min)\b)', s) and n not in ('12', '15', '19', '29', '39'): fuites.append((f, n))
for f, n in fuites: print('   nombre à regarder :', f, n)
dis(not fuites, 'aucun montant de prix-internes.json dans les pages et les données publiées')
dis('_content/prix-internes.json' not in fichiers and 'A-VALIDER-renaud.md' not in fichiers, 'prix-internes.json et A-VALIDER-renaud.md restent hors du dépôt public')

# 2. mots et signes interdits
for f in textes:
    if not f.endswith('.html'): continue
    brut = open(os.path.join(R, f), encoding='utf-8').read(); v = visible(brut)
    pb = []
    for mot in ('patron', 'OPCO', 'ABARCO'):
        if re.search(r'\b' + mot, v, re.I): pb.append(mot)
    if '—' in v or '–' in v: pb.append('tiret long')
    if ';' in v: pb.append(f'{v.count(";")} point(s)-virgule(s)')
    if NOUVEAU.match(f): dis(not pb, f'{f} : zéro « patron », OPCO, ABARCO, tiret long, point-virgule' + (' → ' + ', '.join(pb) if pb else ''))
    elif pb: print('   (page existante non modifiée)', f, ':', ', '.join(pb))
    if not f.startswith('media/'): dis(bool(re.search(r'<meta name="robots" content="noindex,nofollow">', brut)), f'{f} : noindex,nofollow présent') if 'noindex,nofollow' not in brut else None
sans = [f for f in textes if f.endswith('.html') and not f.startswith('.') and 'noindex,nofollow' not in open(os.path.join(R, f), encoding='utf-8').read()]
dis(not sans, 'noindex,nofollow présent sur toutes les pages' + (' sauf ' + ', '.join(sans) if sans else ''))

# 3. pages brouillon : ni menu, ni plan du site, ni lien
liens = []
for f in textes:
    if f.endswith(('.html', '.xml', '.js')) and not f.startswith('.'):
        s = open(os.path.join(R, f), encoding='utf-8').read()
        for d in drafts:
            if f.startswith(d.strip('/') + '/') or (f.startswith('boutique/') and d.startswith('/boutique/')): continue
            if re.search(r'(href="[^"]*|lab\.isaxio\.com/|\'\.\./)' + d.strip('/') + r'/', s): liens.append((f, d))
dis(not liens, f'pages brouillon {drafts} : aucun lien, absentes du menu et du plan du site' + (' → ' + str(liens) if liens else ''))
dis(all(os.path.exists(R + d + 'index.html') for d in drafts), 'pages brouillon construites, accessibles par adresse directe')
dis('id="charte"' not in open(R + '/gratuit/index.html', encoding='utf-8').read(), 'ancre #charte absente de /gratuit/ tant que charte-modele est en brouillon')

# 4. PDF : s'ouvrent, une page A4, polices incluses
for f in sorted(x for x in fichiers if x.endswith('.pdf')):
    b = open(os.path.join(R, f), 'rb').read()
    n = len(re.findall(rb'/Type\s*/Page\b(?!s)', b))
    dis(b[:5] == b'%PDF-' and n == 1 and b.rstrip().endswith(b'%%EOF'), f'{f} : PDF valide, {n} page, {len(b)//1024} Ko')
attendus = [f'checklist-{c}.pdf' for c in ('donnees', 'voix', 'jouet')] + [f'fiche-profil-{p}.pdf' for p in ('inquiet', 'curieux', 'deborde', 'accro')] + \
    [f'checklist-{c}-carrousel-{i}.png' for c in ('donnees', 'voix', 'jouet') for i in range(1, 6)] + [f'quiz-profil-{p}.png' for p in ('inquiet', 'curieux', 'deborde', 'accro')]
manque = [a for a in attendus if not os.path.exists(f'{R}/media/ressources/{a}')]
dis(not manque, f'{len(attendus)} fichiers attendus dans media/ressources/' + (' manquent ' + str(manque) if manque else ''))
dis(os.path.exists(R + '/media/partage-lab.jpg'), 'image de partage media/partage-lab.jpg présente')

# 5. le manifeste a quitté le site (brief du 22/12/2026, §1.3) : zéro trace dans tout ce qui est publié (HTML, scripts, styles, données, plan du site, PDF)
TRACES = re.compile(r"manifeste|[Rr]ègles? n[°o ]?\d|[Rr]ègles? \d|règles qui te parlent|sign(é|ées?) par deux humains|écrit(es)? par une IA|"
    r"[Pp]ersonne n.est en retard|[Tt]u réfléchis d.abord|[Rr]ien ne part sans toi|[Jj]e me trompe avec aplomb|[Tt]u sais où vont tes données|"
    r"[Ll]e problème d.abord|[Rr]egarde ta journée avant de paniquer|[Dd]is quand tu t.en sers|[Uu]n usage qui tient vaut mieux|[Oo]n apprend en faisant|"
    r"dix règles|10 règles|regle-\d|10-regles|[Ss]igne(r)? le manifeste|SIGNE_MANIFESTE")
publies = [f for f in fichiers if not f.startswith(('_', '.')) and re.search(r'\.(html|js|css|json|xml|txt|md|svg)$', f)]
traces = []
for f in publies:
    for i, l in enumerate(open(os.path.join(R, f), encoding='utf-8').read().split('\n'), 1):
        for m in TRACES.finditer(l): traces.append(f'{f}:{i} « {m.group(0)} »')
pdfs = [os.path.join(R, f) for f in fichiers if f.endswith('.pdf') and not f.startswith('_')]
swift = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pdf-texte.swift')
if pdfs and os.path.exists(swift):
    txt = subprocess.run(['swift', swift] + pdfs, capture_output=True, text=True).stdout
    for bloc in txt.split('=== ')[1:]:
        nom, corps = bloc.split('\n', 1)
        for m in TRACES.finditer(re.sub(r'\s+', ' ', corps)): traces.append(f'{os.path.relpath(nom, R)} (PDF) « {m.group(0)} »')
for t in traces: print('   trace :', t)
dis(not traces, f'aucune trace du manifeste dans les {len(publies)} fichiers publiés et les {len(pdfs)} PDF')
for ancien in ('/manifeste/', '/regles/'):
    doc = open(R + ancien + 'index.html', encoding='utf-8').read() if os.path.exists(R + ancien + 'index.html') else ''
    dis('http-equiv="refresh" content="0; url=../"' in doc and 'noindex' in doc and "Aller à l'accueil" in doc, f'{ancien} : renvoi immédiat vers l\'accueil, noindex, lien de secours')
plan = open(R + '/sitemap.xml', encoding='utf-8').read()
dis('/manifeste/' not in plan and '/regles/' not in plan, 'les anciennes adresses ne sont pas dans le plan du site')
dis(os.path.exists(R + '/_archives/manifeste/manifeste-source.html'), 'archives du manifeste rangées dans _archives/manifeste/ (hors du site publié)')
# 6. tunnel (brief du 22/12/2026) : redirections, pages merci hors du plan du site, bonus, Cercle hors menu
for ancien, cible in (('/seance/', '../coaching/'), ('/cohorte/', '../programme/')):
    doc = open(R + ancien + 'index.html', encoding='utf-8').read()
    dis(f'content="0; url={cible}"' in doc and 'noindex' in doc, f'{ancien} renvoie vers {cible[2:]}')
dis(not re.search(r'/merci/|/seance/|/cohorte/', plan), 'pages merci et anciennes adresses absentes du plan du site')
for m in ('cours', 'programme', 'coaching', 'cadeau'):
    doc = open(R + f'/merci/{m}/index.html', encoding='utf-8').read()
    dis('noindex,nofollow' in doc and '/telecharger' not in doc and not re.search(r'href="[^"]+\.pdf"', doc), f'/merci/{m}/ : noindex, aucun lien de téléchargement payant')
acc = open(R + '/index.html', encoding='utf-8').read()
dis('cercle/' not in re.search(r'<nav[^>]*class="[^"]*menu.*?</nav>|<header.*?</header>', acc, re.S).group(0), 'le Cercle n\'est pas dans le menu principal')
b = par_id['programme'].get('bonus') or {}
dis(not b.get('date_limite') or 'data-fin="' + b['date_limite'] + '"' in open(R + '/programme/index.html', encoding='utf-8').read() or K.bonus_actif(par_id['programme']) is None, 'bonus du programme : affiché avec sa date réelle seulement, retiré après')
# 7 bis. l'appel principal de l'accueil (brief refonte) : prochain cours, jamais avant PROCHAIN_COURS, prix du lien en place, paiement direct
_cta = re.search(r'<a class="btn rouge cta" href="([^"]+)" data-resa-date="([^"]*)"[^>]*><span class="cta-l"[^>]*>(.*?)</span>', acc, re.S)
_pc = par_id['cours-mercredi']
dis(bool(_cta) and _cta.group(2) >= (CFG.get('PROCHAIN_COURS') or '') and (H.unescape(_cta.group(3)).replace('\u202f', ' ').replace('\xa0', ' ').count(f"{_pc['prix']} €") == 1 or not _pc.get('lien_stripe'))
    and (_cta.group(1).startswith(_pc.get('lien_stripe') or 'ia-au-quotidien') ), "accueil : bouton principal = prochain cours (date, 12 h, 1 h, prix) et paiement direct")
dis(acc.count('class="btn rouge cta"') >= 4, "accueil : le bouton du cours revient en haut, après « Ce que tu sauras faire », après le calculateur et en bas")
# 7. un seul bouton principal par page (une seule action en rouge, hors cartes de l'accueil et résultats cachés du quiz)
def cible(h):
    h = H.unescape(h)
    if h.startswith('mailto:'): h = 'écrire : ' + re.sub(r'.*subject=([^&]*).*', r'\1', h)
    if 'scan' in h.lower(): return 'le scan offert'   # la section #scan et sa réservation : une seule action
    return re.sub(r'^(\.\./)+', '/', h)
for p in ['', 'pro', 'voix-clonee', 'donnees', 'enfants', 'programme', 'coaching', 'cadeau', 'dirigeants', 'equipes', 'cercle', 'gratuit', 'kits'] + [f'merci/{m}' for m in ('cours', 'programme', 'coaching', 'cadeau')]:
    doc = open(f'{R}/{p}/index.html' if p else f'{R}/index.html', encoding='utf-8').read()
    corps = re.search(r'<main.*?</main>', doc, re.S).group(0) + ''.join(re.findall(r'<aside class="barre-mob.*?</aside>', doc, re.S))
    corps = re.sub(r'<section class="page bloc" id="(formules|offres-pro)".*?</section>', '', corps, flags=re.S)   # les cartes de formules ont chacune leur bouton
    rouges = {cible(m.group(1)) for m in re.finditer(r'<a class="btn rouge[^"]*"[^>]*href="([^"]+)"', corps)}
    ancre = {x for x in rouges if x.startswith('#')}   # la barre mobile renvoie à la section du bouton principal
    dis(len(rouges - ancre) <= 1, f'/{p + "/" if p else ""} : un seul bouton principal → {sorted(rouges - ancre)}')
print(f'{ko} échec(s)' if ko else 'contrôles : tout est bon'); sys.exit(1 if ko else 0)
