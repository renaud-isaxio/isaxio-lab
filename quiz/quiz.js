// Quiz « Quel est ton profil face à l'IA ? ». Tout se passe dans le navigateur : aucune réponse n'est envoyée.
(function () {
  var D = JSON.parse(document.getElementById('q-donnees').textContent);
  var ORDRE = ['I', 'C', 'D', 'A'];
  var N = D.questions.length;
  var rep = [], n = 0, minuterie;
  var $ = function (i) { return document.getElementById(i); };
  var intro = $('q-intro'), jeu = $('q-jeu'), res = $('q-res');

  // Questions 1 à 7 : un point par réponse. Le plus de points gagne. À égalité, la question 1 tranche.
  function profil(lettres) {
    var s = { I: 0, C: 0, D: 0, A: 0 }, i;
    for (i = 0; i < 7; i++) s[lettres[i]]++;
    var max = Math.max(s.I, s.C, s.D, s.A);
    var ex = ORDRE.filter(function (l) { return s[l] === max; });
    if (ex.length === 1) return ex[0];
    if (ex.indexOf(lettres[0]) > -1) return lettres[0];
    for (i = 1; i < 7; i++) if (ex.indexOf(lettres[i]) > -1) return lettres[i];
    return ex[0];
  }
  window.IsaxioQuiz = { profil: profil };

  function montre(q) {
    n = q;
    var Q = D.questions[n];
    $('q-num').textContent = 'Question ' + (n + 1) + ' sur ' + N;
    var b = jeu.querySelector('.q-barre');
    b.setAttribute('aria-valuenow', n);
    b.firstElementChild.style.transform = 'scaleX(' + (n / N) + ')';
    $('q-titre').textContent = Q.q;
    var z = $('q-rep'); z.textContent = '';
    Q.r.forEach(function (r, i) {
      var l = document.createElement('label'), inp = document.createElement('input'), t = document.createElement('span');
      inp.type = 'radio'; inp.name = 'q'; inp.value = String(i); inp.checked = rep[n] === i;
      t.textContent = r[0];
      l.appendChild(inp); l.appendChild(t); z.appendChild(l);
      inp.addEventListener('change', function () { rep[n] = i; $('q-suite').disabled = false; });
      // au doigt ou à la souris, on passe tout seul à la suite. Au clavier, on valide avec Entrée ou « Suivant ».
      l.addEventListener('click', function (e) { if (e.detail > 0) { clearTimeout(minuterie); minuterie = setTimeout(suite, 260); } });
    });
    $('q-suite').disabled = rep[n] === undefined;
    $('q-suite').firstChild.textContent = n === N - 1 ? 'Voir mon profil ' : 'Suivant ';
    $('q-retour').textContent = n === 0 ? 'Quitter' : 'Retour';
    var c = z.querySelector('input:checked') || z.querySelector('input');
    if (c) c.focus({ preventScroll: true });
    $('quiz').scrollIntoView({ block: 'start' });
  }
  function suite() {
    clearTimeout(minuterie);
    if (rep[n] === undefined || jeu.hidden) return;
    if (n < N - 1) montre(n + 1); else resultat();
  }
  function carte(id, lettre) {
    var g = document.getElementById('o-' + id); if (!g) return null;
    var c = g.content.cloneNode(true), a = D.accroches[id];
    if (a && typeof a !== 'string') a = a[lettre];
    if (a) { var p = c.querySelector('.acc'); p.textContent = a; p.hidden = false; }
    return c;
  }
  function resultat() {
    var lettres = rep.slice(0, 7).map(function (i, q) { return D.questions[q].r[i][1]; });
    var L = profil(lettres), P = D.profils[L], couloir = D.questions[N - 1].r[rep[N - 1]][1];
    $('r-nom').textContent = P.nom;
    $('r-texte').textContent = P.texte;
    $('r-ct').textContent = P.ct;
    var ol = $('r-conseils'); ol.textContent = '';
    P.conseils.forEach(function (c, i) {
      var li = document.createElement('li'), s = document.createElement('span'), d = document.createElement('div');
      s.textContent = i + 1; d.textContent = c; li.appendChild(s); li.appendChild(d); ol.appendChild(li);
    });
    var rg = $('r-regles'); rg.textContent = '';
    P.regles.forEach(function (r) {
      var a = document.createElement('a'); a.className = 'o-regle'; a.href = '../manifeste/#regle-' + r[0];
      var g = document.createElement('span'); g.className = 'gros'; g.textContent = (r[0] < 10 ? '0' : '') + r[0];
      var t = document.createElement('span'), sm = document.createElement('small'), b = document.createElement('b');
      sm.textContent = 'Règle ' + r[0] + ' du manifeste'; b.textContent = r[1];
      t.appendChild(sm); t.appendChild(b); a.appendChild(g); a.appendChild(t); rg.appendChild(a);
    });
    var ids = P.offres[couloir] || [];
    var o1 = $('r-offre'), o2 = $('r-offre2'); o1.textContent = ''; o2.textContent = '';
    if (ids[0]) o1.appendChild(carte(ids[0], L));
    $('r-second').hidden = !ids[1];
    if (ids[1]) o2.appendChild(carte(ids[1], L));
    var img = '../media/ressources/quiz-profil-' + P.cle + '.png';
    $('r-fiche').href = '../media/ressources/fiche-profil-' + P.cle + '.pdf'; $('r-fiche-nom').textContent = '« ' + P.nom + ' »';
    $('r-img').src = img; $('r-img').alt = 'Image de partage : je suis ' + P.nom + ' face à l\'IA';
    $('r-dl').href = img;
    document.querySelectorAll('#q-res input[name=profil]').forEach(function (i) { i.value = P.cle; });
    document.querySelectorAll('#q-res input[name=couloir]').forEach(function (i) { i.value = couloir === 'equipe' ? 'entreprise' : couloir; });
    res.dataset.profil = P.cle; res.dataset.couloir = couloir;
    jeu.hidden = true; res.hidden = false;
    $('quiz').scrollIntoView({ block: 'start' });
    $('r-nom').focus({ preventScroll: true });
    if (window.umami && umami.track) umami.track('quiz-termine'); // sans le profil ni le couloir : les réponses restent dans le navigateur
  }

  $('q-go').addEventListener('click', function () { intro.hidden = true; jeu.hidden = false; montre(0); });
  jeu.addEventListener('submit', function (e) { e.preventDefault(); suite(); });
  $('q-retour').addEventListener('click', function () {
    if (n === 0) { jeu.hidden = true; intro.hidden = false; $('q-go').focus(); } else montre(n - 1);
  });
  $('q-refaire').addEventListener('click', function () { rep = []; res.hidden = true; jeu.hidden = false; montre(0); });
  $('r-copie').addEventListener('click', function () {
    var u = location.origin + location.pathname, ok = $('r-copie-ok');
    var fin = function (t) { ok.textContent = t; };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(u).then(function () { fin('Lien copié.'); }, function () { fin(u); });
    else fin(u);
  });
})();
