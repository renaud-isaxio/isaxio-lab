// Isaxio Lab, boutique de kits : filtre, copie du prompt, page « Retrouver mes kits », mesures Umami (sans cookie).
(function () {
  function mesure(nom, d) { try { if (window.umami && umami.track) umami.track(nom, d); } catch (x) {} }

  // filtre : visible seulement avec JavaScript, sinon tous les kits restent affichés
  var F = document.querySelector('[data-filtres]');
  if (F) {
    F.hidden = false;
    F.addEventListener('click', function (e) {
      var b = e.target.closest('[data-filtre]'); if (!b) return;
      var f = b.dataset.filtre, n = 0;
      F.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      document.querySelectorAll('[data-gamme]').forEach(function (c) { c.hidden = f !== 'tous' && c.dataset.gamme !== f; if (!c.hidden) n++; });
      document.querySelector('[data-filtre-dit]').textContent = n + ' kits affichés';
    });
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest('[data-kit-achat]');
    if (a && a.getAttribute('aria-disabled') !== 'true') {
      if (a.dataset.kitAchat === 'pack-kits') mesure('bundle-clic-achat', { prix: Number(a.dataset.prix) });
      else mesure('kit-clic-achat', { kit: a.dataset.kitAchat, prix: Number(a.dataset.prix) });
    }
    var b = e.target.closest('[data-copie]'); if (!b) return;
    var z = document.getElementById(b.dataset.copie);
    function dit(t) { b.textContent = t; setTimeout(function () { b.textContent = 'Copier le prompt'; }, 2600); }
    function choisir() { var r = document.createRange(); r.selectNodeContents(z); var s = getSelection(); s.removeAllRanges(); s.addRange(r); dit('Sélectionné, copie-le'); }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(z.textContent).then(function () { dit('Copié, colle-le dans ton assistant'); }, choisir);
    else choisir();
  });

  // une page de kit vue, puis la fiche offerte réellement atteinte
  window.addEventListener('load', function () {
    var v = document.querySelector('[data-kit-vue]'), f = document.querySelector('[data-apercu]');
    if (!v) return;
    mesure('kit-vue', { kit: v.dataset.kitVue });
    if (f && 'IntersectionObserver' in window) {
      var o = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { o.disconnect(); mesure('kit-apercu', { kit: f.dataset.apercu }); } }, { rootMargin: '0px 0px -40% 0px' });
      o.observe(f);
    }
  });

  var R = document.querySelector('[data-retrouver]');
  if (R) R.addEventListener('submit', function (e) {
    e.preventDefault();
    var b = R.querySelector('button'), err = R.querySelector('.erreur'), ok = R.nextElementSibling;
    err.hidden = true; b.disabled = true;
    fetch(R.action, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email: R.email.value.trim(), site_web: R.site_web.value }) })
      .then(function (r) {
        if (r.ok) { ok.textContent = 'Si cette adresse correspond à un achat, le lien arrive dans une minute. Regarde aussi dans les indésirables.'; ok.hidden = false; R.hidden = true; ok.focus(); return; }
        err.textContent = r.status === 429 ? 'Trop de demandes. Réessaie dans une heure.' : r.status === 400 ? 'Vérifie ton adresse email.' : 'Ça n\'est pas passé. Réessaie dans quelques minutes.';
        err.hidden = false; b.disabled = false;
      }, function () { err.textContent = 'Ça n\'est pas passé. Vérifie ta connexion.'; err.hidden = false; b.disabled = false; });
  });
})();
