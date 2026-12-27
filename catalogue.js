// Isaxio Lab : le formulaire commun (signature, ressources, quiz, liste d'attente).
(function () {
  // déjà inscrit sur cet appareil : les checklists restent ouvertes
  var ok = false; try { ok = localStorage.getItem('lab-ok') === '1'; } catch (x) {}
  if (ok) document.querySelectorAll('[data-verrou]').forEach(function (v) { v.hidden = false; var f = document.querySelector('form[data-ouvre="' + v.id + '"]'); if (f) f.closest('.sous-form').hidden = true; });
  document.querySelectorAll('form.fx:not([data-retrouver])').forEach(function (f) {
    var merci = f.nextElementSibling, err = f.querySelector('.erreur'), b = f.querySelector('button[type=submit]');
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      err.hidden = true;
      if (f.hasAttribute('data-apercu-seul')) { // formulaire pas encore branché : rien ne part
        merci.className += ' fx-apercu'; merci.textContent = "Aperçu : ce formulaire n'est pas encore branché. Rien n'a été envoyé."; merci.hidden = false; merci.focus(); return;
      }
      var d = {};
      new FormData(f).forEach(function (v, k) { d[k] = String(v).trim(); });
      function fin() {
        merci.textContent = (f.dataset.merci || 'Merci.').replace('{prenom}', d.prenom || '');
        merci.hidden = false; f.hidden = true; merci.focus();
        if (f.dataset.ouvre) {
          var v = document.getElementById(f.dataset.ouvre); if (v) v.hidden = false;
        }
        try { localStorage.setItem('lab-ok', '1'); } catch (x) {}
        f.dispatchEvent(new CustomEvent('fx-ok', { bubbles: true }));
      }
      // champ piège rempli : c'est un robot, on fait comme si de rien n'était et on n'envoie rien
      if (d.site_web) { fin(); return; }
      delete d.site_web;
      d.nouvelles = d.nouvelles === 'oui' ? 'oui' : 'non';
      d.page = location.pathname;
      b.disabled = true;
      fetch(f.action, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(d) })
        .then(function (r) { if (!r.ok) throw new Error(r.status); try { if (window.umami && umami.track) umami.track('email-laisse', { page: location.pathname }); } catch (x) {} fin(); })
        .catch(function () { b.disabled = false; err.hidden = false; });
    });
  });
})();
