// Isaxio Lab : bandeau du mois, pastilles de dates, simulateurs, barre fixe sur mobile. Rien n'est envoyé : tout se calcule dans le navigateur.
(function () {
  var MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];
  var MOIS_COURT = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'];
  function iso(d) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }

  // ─── dates : le même calcul que la page du cours (mêmes mercredis fermés, même heure limite)
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-resa-date]');
    if (b && b.dataset.resaDate) try { localStorage.setItem('iaq-date', b.dataset.resaDate); } catch (x) {}
  });
  var R = window.LAB_DATES, dates = [];
  if (R) {
    var now = new Date(), d = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    var ecart = (3 - d.getDay() + 7) % 7;
    if (ecart === 0 && (now.getHours() > R.limite[0] || (now.getHours() === R.limite[0] && now.getMinutes() >= R.limite[1]))) ecart = 7;
    d.setDate(d.getDate() + ecart);
    while (dates.length < 12) { if (R.fermees.indexOf(iso(d)) < 0 && iso(d) >= (R.debut || '')) dates.push(new Date(d)); d.setDate(d.getDate() + 7); }

    // bandeau : le mois en cours tant qu'il lui reste deux cours, sinon le suivant
    var b = document.querySelector('[data-bandeau]');
    if (b) {
      var mois = [];
      dates.forEach(function (x) { var k = x.getFullYear() * 12 + x.getMonth(); if (!mois.length || mois[mois.length - 1].k !== k) mois.push({ k: k, l: [] }); mois[mois.length - 1].l.push(x); });
      var m = mois[0]; if (m && m.l.length < 2 && mois[1]) m = mois[1];
      if (!m) b.hidden = true;
      else {
        var l = m.l, nom = MOIS[l[0].getMonth()], courant = l[0].getMonth() === now.getMonth() && l[0].getFullYear() === now.getFullYear();
        var t = (courant ? 'Ce mois-ci au Lab' : 'En ' + nom + ' au Lab') + ' · ' +
          (l.length === 1 ? '1 cours débutant, le mercredi ' + l[0].getDate() + ' ' + nom : l.length + ' cours débutants, du mercredi ' + l[0].getDate() + ' au mercredi ' + l[l.length - 1].getDate() + ' ' + nom);
        b.querySelector('[data-b-texte]').textContent = t;
      }
    }
    // pastilles : les 4 prochains mercredis
    document.querySelectorAll('[data-pastilles]').forEach(function (p) {
      var a = p.querySelectorAll('a.pastille');
      a.forEach(function (x, i) {
        var y = dates[i]; if (!y) { x.remove(); return; }
        x.textContent = 'mer. ' + y.getDate() + ' ' + MOIS_COURT[y.getMonth()];
        x.href = x.href.replace(/mercredi=[\d-]+/, 'mercredi=' + iso(y));
      });
    });
    var proch = dates[0];
    if (proch) {
      document.querySelectorAll('[data-prochain]').forEach(function (e) { e.textContent = proch.getDate() + ' ' + MOIS[proch.getMonth()]; });
      document.querySelectorAll('[data-prochain-court]').forEach(function (e) { e.textContent = 'mer. ' + proch.getDate() + ' ' + MOIS_COURT[proch.getMonth()]; });
      document.querySelectorAll('[data-resa-date]').forEach(function (b) {
        var id = iso(proch);
        if (b.dataset.resaDate === id) return;
        b.dataset.resaDate = id;
        if (/client_reference_id=mercredi-/.test(b.href)) b.href = b.href.replace(/mercredi-[\d-]+/, 'mercredi-' + id);
        var l = b.querySelector('[data-cta-libelle]');
        if (l) l.textContent = l.textContent.replace(/mercredi \d+(er)? [a-zéû]+/, 'mercredi ' + proch.getDate() + (proch.getDate() === 1 ? 'er' : '') + ' ' + MOIS[proch.getMonth()]);
      });
    }
  }

  // ─── simulateurs
  function nb(i) { var v = parseFloat(String(i.value).replace(',', '.')); return isFinite(v) && v > 0 ? v : 0; }
  function fr(n) { return Math.round(n).toLocaleString('fr-FR').replace(/\s/g, ' '); }
  document.querySelectorAll('[data-sim]').forEach(function (s) {
    var champs = s.querySelectorAll('input'), sortie = s.querySelector('output');
    function calc() {
      var part = 0, heures = 0, valeur = 0;
      champs.forEach(function (c) {
        if (c.type === 'range') part = nb(c) / 100;
        else if (/valeur/.test(c.id)) valeur = nb(c);
        else heures += nb(c);
      });
      if (sortie) sortie.textContent = Math.round(part * 100) + ' %';
      var h = heures * part * 47;
      var r = function (k) { return s.querySelector('[data-r="' + k + '"]'); };
      r('h').textContent = fr(h);
      if (r('j')) r('j').textContent = fr(Math.round(h) / 7);
      if (r('e')) r('e').textContent = fr(h * valeur);
    }
    champs.forEach(function (c) { c.addEventListener('input', calc); });
    calc();
  });

  // ─── barre fixe sur mobile : après le haut de page, jamais par-dessus la réservation ou la clôture
  var barre = document.querySelector('[data-barre]');
  if (barre && 'IntersectionObserver' in window) {
    var haut = document.querySelector('.hero-s') || document.querySelector('main > section, main > div'), caches = document.querySelectorAll('[data-cloture], #resa, #reserver');
    var hautVu = true, cacheVu = new Set();
    function maj() {
      var montre = !hautVu && cacheVu.size === 0;
      barre.hidden = !montre;
      document.body.classList.toggle('avec-barre', montre);
    }
    if (haut) new IntersectionObserver(function (es) { hautVu = es[0].isIntersecting; maj(); }).observe(haut);
    var o = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) cacheVu.add(e.target); else cacheVu.delete(e.target); }); maj(); });
    caches.forEach(function (c) { o.observe(c); });
  }
})();

// Boutique : le bouton d'achat d'un kit reste inactif tant que les deux cases de renonciation ne sont pas cochées.
(function () {
  document.querySelectorAll('[data-retract]').forEach(function (b) {
    var cases = b.querySelectorAll('[data-case]'), btn = b.querySelector('[data-achat]'), aide = b.querySelector('[data-retract-aide]');
    if (!btn) return;
    var base = btn.getAttribute('href');
    function maj() {
      var ok = Array.prototype.every.call(cases, function (c) { return c.checked; });
      if (ok) { btn.removeAttribute('aria-disabled'); btn.removeAttribute('tabindex'); } else { btn.setAttribute('aria-disabled', 'true'); btn.setAttribute('tabindex', '-1'); }
      // Stripe garde la trace de l'accord : client_reference_id porte la date de la renonciation
      if (ok && /^https:\/\/(buy|checkout)\.stripe\.com\//.test(base)) btn.href = base + (base.indexOf('?') < 0 ? '?' : '&') + 'client_reference_id=renonciation-' + Date.now() + (b.querySelector('[data-conseils]:checked') ? '-conseils' : '');
      else btn.href = base;
      if (aide) aide.textContent = ok ? 'Paiement par Stripe, on ne voit jamais ta carte.' : 'Coche les deux premières cases pour continuer. Paiement par Stripe, on ne voit jamais ta carte.';
    }
    cases.forEach(function (c) { c.addEventListener('change', maj); });
    var cons = b.querySelector('[data-conseils]'); if (cons) cons.addEventListener('change', maj);
    btn.addEventListener('click', function (e) { if (btn.getAttribute('aria-disabled') === 'true') e.preventDefault(); });
    maj();
  });
})();
// bonus du programme : disparaît tout seul après sa date limite (data-fin = dernier jour valable, AAAA-MM-JJ)
(function () {
  var t = new Date(), auj = t.getFullYear() + '-' + String(t.getMonth() + 1).padStart(2, '0') + '-' + String(t.getDate()).padStart(2, '0');
  document.querySelectorAll('[data-fin]').forEach(function (e) { if (auj > e.getAttribute('data-fin')) e.remove(); });
})();
