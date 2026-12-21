/*
 * Luxury Medical Group 3D layer (preview).
 * Small loader: decides whether this device gets the full WebGL world, wires the
 * lightweight interface effects (HUD, 3D tilt, decode labels) and lazy-loads the
 * three.js scene only after the page has finished loading.
 *   ?3d=off   force the static fallback      ?3d=on   skip the low-power checks
 */
(function () {
  var d = document, w = window, html = d.documentElement;
  var me = d.currentScript || d.querySelector('script[src*="lmg-3d.js"]');
  var base = (me && me.getAttribute('data-base')) || './';
  var q = /[?&]3d=(on|off)/.exec(location.search);
  var force = q && q[1];
  var mm = function (s) { return w.matchMedia && w.matchMedia(s).matches; };
  var reduce = mm('(prefers-reduced-motion: reduce)');
  var fine = mm('(pointer: fine)') && mm('(hover: hover)');
  var conn = navigator.connection || {};
  var saveData = conn.saveData || /(^|-)2g/.test(conn.effectiveType || '');
  var lowPower = (navigator.deviceMemory && navigator.deviceMemory < 3) ||
                 (navigator.hardwareConcurrency && navigator.hardwareConcurrency < 4);

  function webgl() {
    try {
      var c = d.createElement('canvas');
      var g = c.getContext('webgl2') || c.getContext('webgl');
      if (!g) return false;
      var ext = g.getExtension('WEBGL_debug_renderer_info');
      var r = ext ? String(g.getParameter(ext.UNMASKED_RENDERER_WEBGL)) : '';
      // Software rasterisers can't hold 60fps: give them the still instead
      return !/swiftshader|llvmpipe|software/i.test(r) || force === 'on';
    } catch (e) { return false; }
  }

  var full = force === 'on' || (force !== 'off' && !reduce && !saveData && !lowPower);
  full = full && webgl();
  html.classList.add(full ? 'lmg3d' : 'lmg3d-static');
  if (reduce) html.classList.add('lmg3d-calm');

  function ready(fn) { if (d.readyState !== 'loading') Promise.resolve().then(fn); else d.addEventListener('DOMContentLoaded', fn); }

  ready(function () {
    // Let the world show through: page wrapper becomes transparent, panels turn to glass
    var wrap = d.body.querySelector(':scope > div[style*="background: #0B0B0C"]');
    if (wrap) wrap.classList.add('lmg3d-wrap');

    var stage = d.createElement('div');
    stage.className = 'lmg3d-stage';
    stage.setAttribute('aria-hidden', 'true');
    stage.style.setProperty('--still', 'url("' + new URL('still.webp', me.src).href + '")');
    d.body.insertBefore(stage, d.body.firstChild);

    var show = full ? showroom() : null;
    hud();
    if (!reduce) { decode(); if (fine) { tilt(); reticle(); } }

    if (!full) return;
    var go = function () {
      import(new URL('scene.min.js', me.src).href).then(function (m) {
        m.start(stage, { mobile: !fine || w.innerWidth < 900, page: pageKind(), route: route(), show: show });
      }).catch(function (e) {
        html.classList.remove('lmg3d'); html.classList.add('lmg3d-static');
        if (w.console) console.warn('LMG 3D off:', e);
      });
    };
    var idle = function () { (w.requestIdleCallback || function (f) { setTimeout(f, 200); })(go, { timeout: 2500 }); };
    if (d.readyState === 'complete') idle(); else w.addEventListener('load', idle);
  });

  /* ---- Showroom: a pinned full-screen stage, one piece on display at a time (home cycles the programs) ---- */
  var HOME_ITEMS = [
    ['metabolic', 'Weight', 'Medical weight management', 'GLP-1 medicine when clinically appropriate, nutrition guidance and weekly check-ins with your care coordinator team.', 'medical-weight-loss/'],
    ['fracture', 'Recovery', 'Injury recovery', 'An evaluation, a return-to-activity plan, nutrition, sleep and peptide options reviewed by your peptide specialist.', 'injury-recovery/'],
    ['reactor', 'Performance', 'Performance optimization', 'For athletes, executives and first responders: optional labs, strength, nutrition, sleep and peptides.', 'performance/'],
    ['peptide', 'Peptides', 'Peptide therapy', 'Specialist-reviewed peptide options, considered only where legally available and clinically appropriate.', 'peptide-library/'],
    ['steroid', 'Hormones', 'Hormone support', 'Peptide-based hormone support with an optional $300 lab panel and weekly care team check-ins.', 'hormone-support/'],
    ['tiers', 'Membership', 'Memberships from $499 to $999 a month', 'Provider evaluation, weekly care coordinator check-ins and concierge support. Cash-pay, no long-term contract.', 'memberships-pricing/']
  ];
  var NAMES = { metabolic: 'Weight', fracture: 'Recovery', broken: 'Lost?', reactor: 'Performance', tiers: 'Membership', badge: 'Responders',
    peptide: 'Peptides', lattice: 'Knowledge', globe: 'Nationwide', team: 'The Team', links: 'Partners', steroid: 'Hormones',
    dial: 'Precision', choices: 'Your Match', bell: 'Concierge', shield: 'Safety', dumbbell: 'Strength' };
  var THEMES = { 'medical-weight-loss': 'metabolic', 'injury-recovery': 'fracture', performance: 'reactor', 'memberships-pricing': 'tiers',
    'first-responders': 'badge', 'peptide-library': 'peptide', learn: 'lattice', locations: 'globe', about: 'team', partners: 'links',
    'hormone-support': 'steroid', 'patient-tools': 'dial', 'eligibility-quiz': 'choices', 'membership-experience': 'bell',
    'safety-and-eligibility': 'shield', 'editorial-policy': 'shield', 'privacy-policy': 'shield', 'data-deletion': 'shield',
    'glp-1-strength-guide': 'dumbbell', '404': 'broken' };
  function showroom() {
    var wrap = d.querySelector('.lmg3d-wrap'); if (!wrap) return null;
    var first = wrap.querySelector(':scope > section'); if (!first) return null;
    var seg = (route().split('/')[0] || '').replace(/\.html$/, '');
    var home = pageKind() === 'home', items;
    var book = (d.querySelector('header a[style*="linear-gradient(120deg"]') || {}).getAttribute ? d.querySelector('header a[style*="linear-gradient(120deg"]').getAttribute('href') : base + 'booking.html';
    if (home) items = HOME_ITEMS.map(function (x) { return { k: x[0], t: x[1], s: x[2], d: x[3], h: base + x[4], c: 'Explore' }; });
    else {
      var k = THEMES[seg] || 'lattice', h1 = d.querySelector('h1');
      var md = (d.querySelector('meta[name=description]') || {}).content || '';
      items = [{ k: k, t: NAMES[k], s: h1 ? h1.textContent.replace(/\s+/g, ' ').trim() : '', d: md, h: book, c: 'Book a free consultation' }];
    }
    var n = items.length;
    var sec = d.createElement('section');
    sec.className = 'lmg3d-show' + (home ? ' multi' : '');
    sec.setAttribute('aria-label', home ? 'The collection' : 'Showroom');
    sec.style.height = (home ? n * 85 + 70 : 150) + 'vh';
    sec.innerHTML = '<div class="pin"><div class="txt"><span class="eb"></span><div class="ttl" role="heading" aria-level="2"></div><div class="spec"></div><p class="desc"></p><a class="cta"></a>' +
      (n > 1 ? '<div class="dots">' + items.map(function (x, i) { return '<i data-i="' + i + '"></i>'; }).join('') + '</div>' : '') + '</div><div class="scrollcue" aria-hidden="true">Scroll</div></div>';
    first.parentNode.insertBefore(sec, first.nextSibling);
    var eb = sec.querySelector('.eb'), ttl = sec.querySelector('.ttl'), spec = sec.querySelector('.spec'), desc = sec.querySelector('.desc'), cta = sec.querySelector('.cta'), txt = sec.querySelector('.txt'), dots = sec.querySelectorAll('.dots i');
    var cur = -1;
    function set(i) {
      if (i === cur) return; cur = i; var x = items[i];
      txt.classList.remove('in'); void txt.offsetWidth;
      eb.textContent = (i < 9 ? '0' : '') + (i + 1) + ') ' + (home ? 'The collection' : 'The showroom');
      ttl.textContent = x.t; spec.textContent = x.s; desc.textContent = x.d; cta.textContent = x.c; cta.setAttribute('href', x.h);
      [].forEach.call(dots, function (dd, j) { dd.classList.toggle('on', j === i); });
      txt.classList.add('in');
    }
    function on() {
      var r = sec.getBoundingClientRect(), total = Math.max(1, r.height - w.innerHeight);
      var p = Math.min(1, Math.max(0, -r.top / total));
      set(Math.min(n - 1, Math.floor(p * n * 0.9999)));
    }
    set(0); w.addEventListener('scroll', on, { passive: true }); on();
    return items.map(function (x) { return x.k; });
  }

  function route() {
    var root = new URL(base, location.href).pathname;
    var p = location.pathname;
    return p.indexOf(root) === 0 ? p.slice(root.length) : p.replace(/^\//, '');
  }
  function pageKind() { return d.querySelector('video[src*="lmg-hero"]') ? 'home' : 'inner'; }

  /* ---- Futuristic interface: corner brackets, depth rail with section ticks ---- */
  function hud() {
    if (w.innerWidth < 900) return;
    var secs = [].slice.call(d.querySelectorAll('main section, .lmg3d-wrap > section, body > section'))
      .filter(function (s) { return s.offsetHeight > 160; });
    if (secs.length < 3) return;
    var h = d.createElement('div');
    h.className = 'lmg3d-hud';
    h.setAttribute('aria-hidden', 'true');
    var ticks = secs.map(function (s, i) { return '<i style="top:' + (i / (secs.length - 1) * 100) + '%"></i>'; }).join('');
    h.innerHTML = '<b class="c tl"></b><b class="c tr"></b><b class="c bl"></b><b class="c br"></b>' +
      '<div class="rail"><div class="fill"></div>' + ticks + '<span class="dot"></span></div>' +
      '<div class="read"><span class="n">01</span><span class="of">/ ' + pad(secs.length) + '</span><span class="lbl"></span></div>';
    d.body.appendChild(h);
    var fill = h.querySelector('.fill'), dot = h.querySelector('.dot'), n = h.querySelector('.n'), lbl = h.querySelector('.lbl'), last = -1;
    var label = function (s) {
      var t = s.getAttribute('aria-label') || ((s.querySelector('h1,h2,h3') || {}).textContent || '');
      t = t.replace(/\s+/g, ' ').trim(); return t.length > 34 ? t.slice(0, 34).replace(/\s+\S*$/, '') + '…' : t;
    };
    var on = function () {
      var m = html.scrollHeight - html.clientHeight, p = m > 0 ? html.scrollTop / m : 0;
      fill.style.height = (p * 100) + '%'; dot.style.top = (p * 100) + '%';
      var mid = w.innerHeight * 0.45, cur = 0;
      for (var i = 0; i < secs.length; i++) if (secs[i].getBoundingClientRect().top < mid) cur = i;
      if (cur !== last) { last = cur; n.textContent = pad(cur + 1); lbl.textContent = label(secs[cur]); lbl.classList.remove('in'); void lbl.offsetWidth; lbl.classList.add('in'); }
    };
    w.addEventListener('scroll', on, { passive: true }); on();
  }
  function pad(x) { return (x < 10 ? '0' : '') + x; }

  /* ---- 3D tilt with light glare on cards, images and video ---- */
  function tilt() {
    var els = d.querySelectorAll('.lux-card, a[style*="padding: 32px"], a[style*="padding: 28px"], img[src*="assets/img/"], section video, article[style*="border-radius"], div[style*="border-radius: 22px"], div[style*="border-radius: 20px"]');
    [].forEach.call(els, function (el) {
      if (el.closest('header,footer,form') || el.offsetWidth > 900) return;
      el.classList.add('lmg3d-tilt');
      var raf = 0, rx = 0, ry = 0;
      el.addEventListener('pointermove', function (e) {
        var r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
        rx = (0.5 - y) * 9; ry = (x - 0.5) * 11;
        el.style.setProperty('--gx', (x * 100) + '%'); el.style.setProperty('--gy', (y * 100) + '%');
        if (!raf) raf = requestAnimationFrame(function () { raf = 0; el.style.transform = 'perspective(900px) rotateX(' + rx.toFixed(2) + 'deg) rotateY(' + ry.toFixed(2) + 'deg) translateZ(10px)'; });
      });
      el.addEventListener('pointerleave', function () { el.style.transform = ''; });
    });
  }

  /* ---- Gold reticle that trails the pointer and locks onto links ---- */
  function reticle() {
    var r = d.createElement('div'); r.className = 'lmg3d-reticle'; r.setAttribute('aria-hidden', 'true');
    d.body.appendChild(r);
    var x = -100, y = -100, cx = x, cy = y, on = false;
    w.addEventListener('pointermove', function (e) {
      x = e.clientX; y = e.clientY;
      if (!on) { on = true; r.classList.add('on'); loop(); }
      var t = e.target.closest && e.target.closest('a,button,summary,input,select,textarea,[role=button]');
      r.classList.toggle('lock', !!t);
    }, { passive: true });
    d.addEventListener('pointerleave', function () { r.classList.remove('on'); });
    d.addEventListener('pointerdown', function () { r.classList.remove('ping'); void r.offsetWidth; r.classList.add('ping'); });
    function loop() {
      cx += (x - cx) * 0.22; cy += (y - cy) * 0.22;
      r.style.transform = 'translate3d(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px,0)';
      requestAnimationFrame(loop);
    }
  }

  /* ---- Eyebrow labels decode like a terminal when they scroll in ---- */
  function decode() {
    if (!('IntersectionObserver' in w)) return;
    var chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#/+';
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        io.unobserve(e.target);
        var el = e.target, txt = el.textContent, len = txt.length, f = 0, total = 26;
        el.setAttribute('aria-label', txt);
        el.style.minWidth = el.offsetWidth + 'px';
        (function step() {
          f++;
          var k = f / total, out = '';
          for (var i = 0; i < len; i++) out += (txt[i] === ' ' || i < k * len) ? txt[i] : chars[(Math.random() * chars.length) | 0];
          el.textContent = out;
          if (f < total) requestAnimationFrame(step); else { el.textContent = txt; el.style.minWidth = ''; }
        })();
      });
    }, { threshold: 0.8 });
    [].forEach.call(d.querySelectorAll('span[style*="letter-spacing: 0.24em"]'), function (el) {
      if (el.children.length === 0 && el.textContent.length < 60) io.observe(el);
    });
  }
})();
