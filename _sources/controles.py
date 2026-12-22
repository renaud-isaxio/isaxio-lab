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
NOUVEAU = re.compile(r'^(index\.html|vente\.|(gratuit|regles|manifeste|quiz|kits|seance|cadeau|dirigeants|equipes|cohorte|soiree|boutique)/|_content/|catalogue\.|media/ressources/|sitemap)')
offres = json.load(open(R + '/_content/offres.json', encoding='utf-8'))['offres']
drafts = sorted({o['page'].split('#')[0] for o in offres if o['statut'] == 'draft' and o.get('page') and not o['page'].startswith('/gratuit')})
if not json.load(open(R + '/_content/config.json', encoding='utf-8')).get('BOUTIQUE_OUVERTE'): drafts = sorted(set(drafts) | {'/boutique/'})

def visible(s):
    s = re.sub(r'<(script|style|template)\b.*?</\1>', lambda m: m.group(0) if 'application/json' in m.group(0)[:80] or m.group(1) == 'template' else '', s, flags=re.S)
    return H.unescape(re.sub(r'<[^>]+>', ' ', s))

# 1. aucun prix autre que les prix publics décidés par Renaud (afficher_prix), code source compris
PUBLICS = {str(o['prix_interne']) for o in offres if o.get('afficher_prix') and o.get('prix_interne') is not None} | {'20'}
prix = {}
for f in textes:
    s = open(os.path.join(R, f), encoding='utf-8').read()
    for m in re.finditer(r'(\d[\d   ]*(?:,\d+)?)(?:\s|&nbsp;|\{NBSP\}| )*(?:€|euros?\b|&euro;)', s):
        v = re.sub(r'\D', '', m.group(1).split(',')[0])
        if v not in PUBLICS: prix.setdefault(f, set()).add(m.group(0).strip())
connus = {'_sources/controles.py'}
for f, v in sorted(prix.items()): print('   prix trouvé :', f, sorted(v))
dis(all(f in connus or f.startswith('ia-au-quotidien/') for f in prix), f'aucun prix autre que les prix publics {sorted(PUBLICS)} € dans les nouvelles pages et les données (la page du cours garde ses propres mentions)')
internes = [str(v['prix']) for v in json.load(open(R + '/_content/prix-internes.json')).values() if isinstance(v, dict) and v.get('prix') and str(v['prix']) not in PUBLICS] if os.path.exists(R + '/_content/prix-internes.json') else []
fuites = []
for f in textes:
    if not NOUVEAU.match(f) or f.endswith('.svg'): continue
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
print(f'{ko} échec(s)' if ko else 'contrôles : tout est bon'); sys.exit(1 if ko else 0)
