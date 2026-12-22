/* STRIP — motion. Slow, scarce, cinematic. Everything here is optional:
   if reduced-motion is set or a CDN script failed, the page is fully static
   (nothing is hidden behind an animation; reveals live in app.js/.rv). */
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce || !window.gsap || !window.ScrollTrigger) return;
  var gsap = window.gsap, ST = window.ScrollTrigger;
  gsap.registerPlugin(ST);

  function start() {
    /* inertia scroll */
    if (window.Lenis) {
      try {
        var lenis = new window.Lenis({ lerp: 0.09, wheelMultiplier: 0.9, smoothWheel: true });
        lenis.on('scroll', ST.update);
        gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
        gsap.ticker.lagSmoothing(0);
        document.documentElement.style.scrollBehavior = 'auto';
        document.addEventListener('click', function (e) {
          var a = e.target.closest && e.target.closest('a[href^="#"], a[href^="/#"]'); if (!a) return;
          var id = a.getAttribute('href').replace(/^\/?#/, ''); if (!id) return;
          var el = document.getElementById(id); if (!el) return;
          if (a.getAttribute('href').charAt(0) === '/' && location.pathname !== '/') return;
          e.preventDefault(); lenis.scrollTo(el, { offset: -70, duration: 1.2 }); history.replaceState(null, '', '#' + id);
        });
      } catch (_) {}
    }

    /* hero: slow Ken Burns on the still */
    var heroImg = document.querySelector('.hero-media > img');
    if (heroImg) gsap.fromTo(heroImg, { scale: 1.18, transformOrigin: '100% 20%' }, { scale: 1.26, transformOrigin: '100% 20%', duration: 26, ease: 'sine.inOut', repeat: -1, yoyo: true });

    /* full-bleed bands move slower than the page */
    gsap.utils.toArray('.band-ph .ph > img').forEach(function (img) {
      gsap.fromTo(img, { yPercent: -7 }, { yPercent: 7, ease: 'none',
        scrollTrigger: { trigger: img.closest('.band-ph'), start: 'top bottom', end: 'bottom top', scrub: true } });
    });

    /* edge photos drift toward the text as they pass */
    gsap.utils.toArray('.edge-ph .ph > img').forEach(function (img) {
      var right = img.closest('.edge').classList.contains('flip');
      gsap.fromTo(img, { xPercent: right ? 3 : -3, scale: 1.06 }, { xPercent: right ? -3 : 3, scale: 1.0, ease: 'none',
        scrollTrigger: { trigger: img.closest('.edge'), start: 'top bottom', end: 'bottom top', scrub: true } });
    });

    /* product on the ledge: a slow lift as it enters */
    gsap.utils.toArray('.ledge > img').forEach(function (img) {
      gsap.fromTo(img, { y: 26, opacity: 0 }, { y: 0, opacity: 1, duration: 1.2, ease: 'power2.out',
        scrollTrigger: { trigger: img, start: 'top 88%', once: true } });
    });

    ST.refresh();
  }
  if (document.readyState === 'complete') start(); else window.addEventListener('load', start);
})();
