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
NOUVEAU = re.compile(r'^(index\.html|vente\.|(gratuit|regles|manifeste|quiz|kits|seance|coaching|programme|cercle|merci|cadeau|dirigeants|equipes|cohorte|soiree|boutique|cgv|pro|atelier|famille)/|_content/|catalogue\.|media/ressources/|sitemap)')
offres = json.load(open(R + '/_content/offres.json', encoding='utf-8'))['offres']
CFG = json.load(open(R + '/_content/config.json', encoding='utf-8'))
drafts = sorted({o['page'].split('#')[0] for o in offres if o['statut'] == 'draft' and o.get('page') and not o['page'].startswith('/gratuit')})

def visible(s):
    s = re.sub(r'<(script|style|template)\b.*?</\1>', lambda m: m.group(0) if 'application/json' in m.group(0)[:80] or m.group(1) == 'template' else '', s, flags=re.S)
    return H.unescape(re.sub(r'<[^>]+>', ' ', s))

# 1. règle d'or des prix (brief du 22/12/2026) : un prix affiché = le prix du lien de paiement en place
sys.path.insert(0, os.path.join(R, '_sources'))
import catalogue as K
import kits as KT
KT.charge(R)
par_id = {o['id']: o for o in offres}
AFFICHES = {re.sub(r'\D', '', K.prix_texte(o)) for o in offres if o['statut'] != 'draft' and K.prix_texte(o)}
_kp = [k['prix'] for k in KT.du_pack()]
KITS_PRIX = {str(x) for x in _kp + [KT.lancement_actif(k)['puis'] for k in KT.D['kits'] if KT.lancement_actif(k)] + [k['prix'] for k in KT.D['kits'] if k['prix'] and k.get('hors_pack')] + [KT.D['pack']['prix'], sum(_kp), sum(_kp) - KT.D['pack']['prix']]}   # prix des kits, total séparé, économie du pack
EXEMPLES = {'7', '95'} | {re.sub(r'\D', '', m) for f in KT.FICHES.values() for m in re.findall(r'(\d[\d ]*)(?:,\d+)?\s*€', f['avant'] + f['situation'] + f['apres'])}   # montants inventés des fiches offertes
CERCLE = {re.sub(r'\D', '', x) for fo in par_id['cercle']['formules'] for x in re.findall(r'\d[\d  ]*\s?€', fo['prix'] + ' ' + fo.get('prix_fondateur', ''))}
import famille as FM
FM.charge(R)
PUBLICS = AFFICHES | CERCLE | {'0'} | ({str(FM.D['cycle']['prix'])} if FM.D['cycle']['prix'] else set()) | {str(x) for x in (FM.D['cycle'].get('prix_ensuite'), FM.D['kit'].get('prix')) if x}   # cycle et kit parents : prix validés par Renaud le 27/12/2026
pages_html = [f for f in textes if f.endswith('.html') and not f.startswith(('_', '.'))]
prix = {}
for f in pages_html:
    v = visible(open(os.path.join(R, f), encoding='utf-8').read())
    autorises = PUBLICS | KITS_PRIX | (EXEMPLES if f.startswith('kits/') else set()) | ({'100'} if f == 'cgv/index.html' else set())
    v = re.sub(r'[\d   ]+\s*€ de ton temps', '', v)   # résultat du simulateur d'heures, pas un prix
    for m in re.finditer(r'(\d[\d   ]*(?:,\d+)?)\s*(?:€|euros?\b)', v):
        n = re.sub(r'\D', '', m.group(1).split(',')[0])
        if n not in autorises: prix.setdefault(f, set()).add(m.group(0).strip())
for f, v in sorted(prix.items()): print('   prix trouvé :', f, sorted(v))
_finis = [k['nom'] for k in KT.D['kits'] if k.get('lancement') and not KT.lancement_actif(k) and k['prix'] != k['lancement']['puis']]
dis(not _finis, 'prix de lancement : tenu, ou remplacé par le prix annoncé' + (' → à passer au prix annoncé (nouveau lien Stripe) : ' + ', '.join(_finis) if _finis else ''))
dis(all(f.startswith('ia-au-quotidien/mentions-legales/') for f in prix), f'règle d\'or : seuls les prix des liens en place sont affichés {sorted(AFFICHES)} € (+ Cercle {sorted(CERCLE)} en prix membre fondateur, + kits {sorted(KITS_PRIX)})')
for o in offres:
    if o['statut'] == 'draft' or not o.get('prix') or o.get('vers_scan'): continue
    if not o.get('lien_stripe') and str(o['prix']) not in AFFICHES:
        trouve = [f for f in pages_html if re.search(r'(?<![\d ])' + str(o['prix']) + r'\s*€', visible(open(os.path.join(R, f), encoding='utf-8').read()))]
        dis(not trouve, f'{o["id"]} : nouveau prix {o["prix"]} € absent du site tant que son lien Stripe manque' + (' → ' + ', '.join(trouve) if trouve else ''))
cours = open(R + '/ia-au-quotidien/index.html', encoding='utf-8').read()
c = par_id['cours-mercredi']
dis(f"{c['prix'] if c.get('lien_stripe') else c['prix_actuel_affiche']}&#8239;€" in cours and (c.get('lien_stripe') or 'buy.stripe.com/8x23cxfF4eJL9mG8Pz7wA00' in cours), 'page du cours : le prix affiché est celui de son lien Stripe')
internes = [str(v['prix']) for v in json.load(open(R + '/_content/prix-internes.json')).values() if isinstance(v, dict) and v.get('prix') and str(v['prix']) not in PUBLICS | KITS_PRIX] if os.path.exists(R + '/_content/prix-internes.json') else []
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
# indexation (choix de Renaud, 24/12/2026) : les pages du plan du site sont ouvertes, toutes les autres restent fermées
_plan = {u.replace('https://lab.isaxio.com', '').lstrip('/') + 'index.html' for u in re.findall(r'<loc>(.*?)</loc>', open(R + '/sitemap.xml', encoding='utf-8').read())}
mal = []
for f in pages_html:
    s = open(os.path.join(R, f), encoding='utf-8').read()
    ouvert = 'content="index,follow"' in s
    if ouvert != (f in _plan) or (not ouvert and 'noindex' not in s): mal.append(f)
dis(not mal and all(os.path.exists(os.path.join(R, f)) for f in _plan), f'indexation : {len(_plan)} pages publiées ouvertes, brouillons, pages merci et adresses de renvoi fermés' + (' → ' + ', '.join(mal) if mal else ''))
dis('Sitemap: https://lab.isaxio.com/sitemap.xml' in open(R + '/robots.txt').read(), 'robots.txt pointe vers le plan du site')

# 3. pages brouillon : ni menu, ni plan du site, ni lien
liens = []
for f in textes:
    if f.endswith(('.html', '.xml', '.js')) and not f.startswith(('.', '_')):   # les dossiers en _ ne sont pas servis
        s = open(os.path.join(R, f), encoding='utf-8').read()
        for d in drafts:
            if f.startswith(d.strip('/') + '/'): continue
            if re.search(r'(href="[^"]*|lab\.isaxio\.com/|\'\.\./)' + d.strip('/') + r'/', s): liens.append((f, d))
dis(not liens, f'pages brouillon {drafts} : aucun lien, absentes du menu et du plan du site' + (' → ' + str(liens) if liens else ''))
dis(all(os.path.exists(R + d + 'index.html') for d in drafts), 'pages brouillon construites, accessibles par adresse directe')
dis('id="charte"' not in open(R + '/gratuit/index.html', encoding='utf-8').read(), 'ancre #charte absente de /gratuit/ tant que charte-modele est en brouillon')

# 4. PDF : s'ouvrent, une page A4, polices incluses
for f in sorted(x for x in fichiers if x.endswith('.pdf')):
    b = open(os.path.join(R, f), 'rb').read()
    n = len(re.findall(rb'/Type\s*/Page\b(?!s)', b))
    longs = n > 1 if 'guide-ia-apres-60-ans' in f else n == 1   # le guide en gros caractères a plusieurs pages
    dis(b[:5] == b'%PDF-' and longs and b.rstrip().endswith(b'%%EOF'), f'{f} : PDF valide, {n} page, {len(b)//1024} Ko')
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
for ancien, cible in (('/seance/', '../coaching/'), ('/cohorte/', '../programme/'), ('/boutique/', '../kits/'), ('/boutique/guide-tpe/', '../../kits/'), ('/ia-au-quotidien/cgv/', '../../cgv/')):
    doc = open(R + ancien + 'index.html', encoding='utf-8').read()
    dis(f'content="0; url={cible}"' in doc and 'noindex' in doc, f'{ancien} renvoie vers /{cible.replace('../', '')}')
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
for p in ['', 'pro', 'voix-clonee', 'donnees', 'enfants', 'programme', 'coaching', 'cadeau', 'dirigeants', 'equipes', 'cercle', 'gratuit', 'kits', 'kits/papiers-et-courriers', 'kits/devoirs-et-revisions', 'kits/budget-familial', 'kits/50-taches', 'kits/merci', 'kits/retrouver', 'kits/proteger-tes-parents', 'famille', 'famille/cycle', 'famille/webinaire'] + [f'merci/{m}' for m in ('cours', 'programme', 'coaching', 'cadeau')]:
    doc = open(f'{R}/{p}/index.html' if p else f'{R}/index.html', encoding='utf-8').read()
    corps = re.search(r'<main.*?</main>', doc, re.S).group(0) + ''.join(re.findall(r'<aside class="barre-mob.*?</aside>', doc, re.S))
    corps = re.sub(r'<section class="page bloc" id="(formules|offres-pro)".*?</section>', '', corps, flags=re.S)   # les cartes de formules ont chacune leur bouton
    rouges = {cible(m.group(1)) for m in re.finditer(r'<a class="btn rouge[^"]*"[^>]*href="([^"]+)"', corps)}
    ancre = {x for x in rouges if x.startswith('#')}   # la barre mobile renvoie à la section du bouton principal
    dis(len(rouges - ancre) <= 1, f'/{p + "/" if p else ""} : un seul bouton principal → {sorted(rouges - ancre)}')
# 8. la boutique de kits : le contenu payant reste hors du dépôt public, et rien ne part en ligne sans paiement
dis(not [f for f in fichiers if f.startswith('_serveur/prive/') and not f.endswith(('LISEZ-MOI.txt', '.assetsignore'))], 'contenu payant (_serveur/prive) hors du dépôt')
prive = os.path.join(R, '_serveur/prive/kits')
if os.path.isdir(prive):
    fuite = []
    publics = {f: visible(open(os.path.join(R, f), encoding='utf-8').read()) if f.endswith('.html') else open(os.path.join(R, f), encoding='utf-8').read() for f in textes}
    offertes = {f['t'] for f in KT.FICHES.values()} | {f['t'] for k in KT.D['kits'] if k.get('public') for f in k['public']['offertes']}
    for k in KT.D['kits']:
        P = json.load(open(f'{prive}/{k["id"]}.json', encoding='utf-8'))
        dis([f['t'] for f in P['fiches']] == KT.SOMMAIRES[k['id']] and len(P['fiches']) == k['nb'], f'{k["id"]} : le sommaire affiché est celui du kit livré ({k["nb"]} fiches)')
        for fi in P['fiches']:
            if fi['t'] in offertes: continue
            for f, v in publics.items():
                v = v.replace('\u202f', ' ').replace('\xa0', ' ')
                extraits = [fi['accroche'], fi['proteger'], *(b['prompt'].split('\n\n')[0] for b in fi['demander'])] if 'demander' in fi else [fi['piege'][:60], fi['prompt'].split('\n')[-1][:60]]
                if any(x in v or x in v.replace('\\n', '\n') for x in extraits): fuite.append(f'{fi["t"]} dans {f}')
    dis(not fuite, 'aucune fiche payante lisible dans le dépôt public' + (' → ' + ', '.join(fuite[:5]) if fuite else ''))
bloquants = ['lien Stripe manquant : ' + n for n in KT.manquants()]
bloquants += ['prix pas encore décidé ({{PRIX}} affiché) : ' + n for n in KT.sans_prix()]
reperes = [f for f in pages_html if '{{' in open(os.path.join(R, f), encoding='utf-8').read()]
dis(bool(KT.sans_prix()) or not reperes, 'aucun repère {{…}} oublié dans une page' + (' → ' + ', '.join(reperes) if reperes else ''))
# 9. l'entrée « famille » : rien d'indécis ne s'affiche, rien ne se paie, rien ne part sans accord
_cy = open(R + '/famille/cycle/index.html', encoding='utf-8').read()
_kp2 = open(R + '/kits/proteger-tes-parents/index.html', encoding='utf-8').read()
dis(bool(FM.D['cycle']['prix'] and FM.D['cycle']['lien_stripe']) or 'buy.stripe.com' not in re.search(r'<main.*?</main>', _cy, re.S).group(0), 'cycle famille : aucun lien de paiement tant que le prix et le lien ne sont pas décidés')
dis(bool(FM.D['cycle']['prix']) or not re.search(r'\d\s*€', re.sub(r'carte cadeau · \d+\s*€', '', visible(re.search(r'<main.*?</main>', _cy, re.S).group(0)))), 'cycle famille : aucun prix du cycle affiché avant validation')
dis('buy.stripe.com' not in re.search(r'<main.*?</main>', _kp2, re.S).group(0) and set(re.findall(r'(\d+)\s*€', visible(re.search(r'<main.*?</main>', _kp2, re.S).group(0)))) <= {str(FM.D['kit'].get('prix'))}, 'kit parents : aucun achat, et seulement le prix validé, tant qu\'il est « Bientôt »')
_ap = [p for p in ('famille', 'famille/cycle', 'famille/webinaire') if '<form' in open(f'{R}/{p}/index.html', encoding='utf-8').read() and ('data-apercu-seul' in open(f'{R}/{p}/index.html', encoding='utf-8').read()) == FM.D['formulaires_branches']]
dis(not _ap, 'famille : formulaires conformes au réglage formulaires_branches')
dis(os.path.exists(f"{R}/media/ressources/{FM.D['guide']['fichier']}.pdf"), 'le guide « L\'IA après 60 ans » est là')
for x in FM.en_attente(): print('   en attente de Renaud :', x)
toml = open(R + '/_serveur/wrangler.toml', encoding='utf-8').read()
bloquants += [f'{v} vide dans wrangler.toml (paiement non livré)' for v in ('LIEN_KIT_PAPIERS', 'LIEN_KIT_DEVOIRS', 'LIEN_KIT_BUDGET', 'LIEN_PACK_KITS', 'LIEN_KIT_TACHES') if re.search(v + r'\s*=\s*""', toml)] + (['base D1 pas encore créée (wrangler.toml)'] if 'A-REMPLIR' in toml else [])
if FM.D['cycle']['lien_stripe'] and not re.search(r'LIEN_CYCLE\s*=\s*"plink_', toml): bloquants.append('cycle famille payable, mais le Worker ne le reconnaît pas (LIEN_CYCLE et email de confirmation à ajouter)')
if FM.D['cycle']['bon_cadeau'] and not re.search(r'LIEN_BON_CYCLE\s*=\s*"plink_', toml): bloquants.append('bon cadeau du cycle payable, mais le Worker ne le reconnaît pas (LIEN_BON_CYCLE et email à ajouter)')
if FM.D['cycle']['bon_cadeau'] and not FM.D['cycle']['prix']: bloquants.append('bon cadeau du cycle rempli sans prix du cycle')
if FM.D['webinaire']['date'] and not FM.D['webinaire']['emails_prets']: bloquants.append('webinaire daté, mais confirmation et rappel avec le lien Google Meet pas en place (webinaire.emails_prets)')
for d in FM.passees(): bloquants.append(f'date passée dans _content/famille.json : {d}')
if not FM.D['formulaires_branches']: bloquants.append('formulaires famille en aperçu : déployer le Worker, puis formulaires_branches à true (_content/famille.json)')
for x in bloquants: print('⛔ avant la mise en ligne :', x)
if bloquants and '--branche' not in sys.argv: ko += len(bloquants)
print(f'{ko} échec(s)' if ko else 'contrôles : tout est bon'); sys.exit(1 if ko else 0)
