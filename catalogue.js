// Isaxio Lab : le formulaire commun (signature, ressources, quiz, liste d'attente).
(function () {
  document.querySelectorAll('form.fx').forEach(function (f) {
    var merci = f.nextElementSibling, err = f.querySelector('.erreur'), b = f.querySelector('button[type=submit]');
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      err.hidden = true;
      var d = {};
      new FormData(f).forEach(function (v, k) { d[k] = String(v).trim(); });
      function fin() {
        merci.textContent = (f.dataset.merci || 'Merci.').replace('{prenom}', d.prenom || '');
        merci.hidden = false; f.hidden = true; merci.focus();
      }
      // champ piège rempli : c'est un robot, on fait comme si de rien n'était et on n'envoie rien
      if (d.site_web) { fin(); return; }
      delete d.site_web;
      d.nouvelles = d.nouvelles === 'oui' ? 'oui' : 'non';
      d.page = location.pathname;
      b.disabled = true;
      fetch(f.action, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(d) })
        .then(function (r) { if (!r.ok) throw new Error(r.status); fin(); })
        .catch(function () { b.disabled = false; err.hidden = false; });
    });
  });
})();
