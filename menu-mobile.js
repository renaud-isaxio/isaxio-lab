// Isaxio Lab : menu mobile (sous 1100 px). Bouton à trois traits, panneau plein écran, Échap pour fermer, focus gardé dans le panneau.
(function () {
  var d = document.documentElement, b = document.querySelector('.menu-b'), p = document.getElementById('menu-p');
  if (!b || !p) return;
  d.classList.add('mjs'); // sans script, le menu reste la liste de liens habituelle
  var f = p.querySelector('.menu-f'), retour = true;
  function ouvrir() { p.hidden = false; b.setAttribute('aria-expanded', 'true'); d.classList.add('menu-ouvert'); f.focus(); }
  function fermer(focus) {
    if (p.hidden) return;
    p.hidden = true; b.setAttribute('aria-expanded', 'false'); d.classList.remove('menu-ouvert');
    if (focus) b.focus({ preventScroll: true });
  }
  b.addEventListener('click', ouvrir);
  f.addEventListener('click', function () { fermer(true); });
  p.addEventListener('click', function (e) { if (e.target.closest('a')) fermer(false); });
  document.addEventListener('keydown', function (e) {
    if (p.hidden) return;
    if (e.key === 'Escape') { e.preventDefault(); fermer(true); return; }
    if (e.key !== 'Tab') return;
    var t = p.querySelectorAll('a[href],button'), a = t[0], z = t[t.length - 1];
    if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
    else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
  });
  var m = matchMedia('(min-width:1100px)');
  (m.addEventListener ? m.addEventListener.bind(m, 'change') : m.addListener.bind(m))(function (x) { if (x.matches) fermer(false); });
})();
