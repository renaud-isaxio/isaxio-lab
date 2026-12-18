// Isaxio Lab : entrées au défilement, frise de lecture, vidéo qui ne tourne que visible.
(function () {
  var d = document.documentElement;
  d.classList.add('js');
  var calme = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // chaque bloc [data-bloc] numérote ses éléments [data-m] pour les faire entrer l'un après l'autre
  document.querySelectorAll('[data-bloc]').forEach(function (b) {
    b.querySelectorAll('[data-m]').forEach(function (e, i) { e.style.setProperty('--i', Math.min(i, 9)); });
  });
  var cibles = document.querySelectorAll('[data-bloc],[data-seul]');
  if (!('IntersectionObserver' in window)) { cibles.forEach(function (c) { c.classList.add('vu'); }); }
  else {
    var o = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('vu'); o.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.08 });
    cibles.forEach(function (c) { o.observe(c); });
  }

  // frise : le point avance avec la lecture
  var frise = document.querySelector('.tete .frise'), attente = false;
  function lu() {
    attente = false;
    var h = d.scrollHeight - innerHeight;
    if (frise) frise.style.setProperty('--lu', h > 0 ? Math.min(1, scrollY / h).toFixed(4) : 0);
  }
  addEventListener('scroll', function () { if (!attente) { attente = true; requestAnimationFrame(lu); } }, { passive: true });
  addEventListener('resize', lu); lu();

  // vidéo : lecture seulement à l'écran, jamais si l'on a demandé moins de mouvement
  document.querySelectorAll('video[data-boucle]').forEach(function (v) {
    if (calme || !('IntersectionObserver' in window)) return;
    new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { var p = v.play(); if (p && p.catch) p.catch(function () {}); } else v.pause(); });
    }, { threshold: 0.25 }).observe(v);
  });

  // rangée des vidéos : flèches et barre d'avancement
  var rang = document.querySelector('.defile');
  if (rang) {
    var barre = document.querySelector('.avance u');
    function av() { var m = rang.scrollWidth - rang.clientWidth; if (barre) barre.style.transform = 'scaleX(' + (m > 0 ? Math.max(.12, rang.scrollLeft / m) : 1) + ')'; }
    rang.addEventListener('scroll', av, { passive: true }); av();
    document.querySelectorAll('[data-pas]').forEach(function (b) {
      b.addEventListener('click', function () { rang.scrollBy({ left: +b.dataset.pas * Math.min(360, rang.clientWidth * .8), behavior: calme ? 'auto' : 'smooth' }); });
    });
  }
})();
