/*
 * Luxury Medical Group design v4: interface + lazy 3D ("Aurum" particle field).
 * The page is complete without this file. It adds motion, the menu drawer and the 3D layer.
 * 3D loads after the page has finished loading, and only on capable devices.
 *   ?3d=off  force the still image       ?3d=on  skip the device checks
 */
(function () {
  var d = document, w = window, html = d.documentElement;
  var me = d.currentScript || d.querySelector('script[src*="v4.js"]');
  var base = (me && me.getAttribute('data-base')) || './';
  var q = /[?&]3d=(on|off)/.exec(location.search), force = q && q[1];
  var mm = function (s) { return w.matchMedia && w.matchMedia(s).matches; };
  var reduce = mm('(prefers-reduced-motion: reduce)');
  var fine = mm('(pointer: fine)') && mm('(hover: hover)');
  var conn = navigator.connection || {};
  var saveData = conn.saveData || /(^|-)2g/.test(conn.effectiveType || '');
  var lowPower = (navigator.deviceMemory && navigator.deviceMemory < 3) || (navigator.hardwareConcurrency && navigator.hardwareConcurrency < 4);
  function gl() {
    try {
      var c = d.createElement('canvas'), g = c.getContext('webgl2') || c.getContext('webgl');
      if (!g) return false;
      var e = g.getExtension('WEBGL_debug_renderer_info'), r = e ? String(g.getParameter(e.UNMASKED_RENDERER_WEBGL)) : '';
      return force === 'on' || !/swiftshader|llvmpipe|software/i.test(r);
    } catch (x) { return false; }
  }
  var full = force === 'on' || (force !== 'off' && !reduce && !saveData && !lowPower);
  full = full && gl();
  html.classList.add(full ? 'v4-3d' : 'v4-static');

  function ready(fn) { if (d.readyState !== 'loading') Promise.resolve().then(fn); else d.addEventListener('DOMContentLoaded', fn); }

  var THEMES = { 'medical-weight-loss': 'torus', 'injury-recovery': 'cell', performance: 'knot', 'memberships-pricing': 'rings',
    'first-responders': 'star', 'peptide-library': 'helix', learn: 'lattice', locations: 'usmap', about: 'heart', partners: 'links',
    'hormone-support': 'hex', 'patient-tools': 'dial', 'eligibility-quiz': 'orbits', 'membership-experience': 'heart',
    'safety-and-eligibility': 'shield', 'editorial-policy': 'shield', 'privacy-policy': 'shield', 'data-deletion': 'shield',
    'glp-1-strength-guide': 'dumbbell', faq: 'nebula', '404': 'nebula' };

  function route() {
    var root = new URL(base, location.href).pathname, p = location.pathname;
    return (p.indexOf(root) === 0 ? p.slice(root.length) : p.replace(/^\//, '')).split('/')[0].replace(/\.html$/, '');
  }

  ready(function () {
    var body = d.body;
    var stage = d.createElement('div'); stage.className = 'stage4'; stage.setAttribute('aria-hidden', 'true');
    stage.style.setProperty('--still', 'url("' + new URL('still.webp', me.src).href + '")');
    body.insertBefore(stage, body.firstChild);

    // inner pages: page wrapper turns transparent, first section carries the page's theme shape
    var wrap = body.querySelector(':scope > div[style*="background: #07070A"]');
    if (wrap) wrap.classList.add('v4-wrap');
    if (!d.querySelector('[data-shape]')) {
      var secs = [].slice.call(d.querySelectorAll('.v4-wrap > section, main > section'));
      var theme = THEMES[route()] || 'nebula';
      secs.forEach(function (s, i) { s.setAttribute('data-shape', i === 0 ? theme : (i % 3 === 1 ? 'nebula' : i % 3 === 2 ? 'logo' : theme)); });
    }

    menu(); cards(); reveal(); counters(); videos();
    if (body.classList.contains('v4-home')) forms();
    if (!reduce && fine) cursor();

    if (!full) return;
    var go = function () {
      import(new URL('aurum.min.js', me.src).href).then(function (m) {
        m.start(stage, { mobile: !fine || w.innerWidth < 900, logo: new URL(base + 'assets/lmg-mark.png', location.href).href });
      }).catch(function (e) { html.classList.remove('v4-3d'); html.classList.add('v4-static'); if (w.console) console.warn('LMG 3D off:', e); });
    };
    var idle = function () { (w.requestIdleCallback || function (f) { setTimeout(f, 200); })(go, { timeout: 2500 }); };
    if (d.readyState === 'complete') idle(); else w.addEventListener('load', idle);
  });

  function menu() {
    var dr = d.getElementById('drawer'), open = d.querySelector('.hd .menu');
    if (!dr || !open) return;
    var close = dr.querySelector('.drawer-x');
    var set = function (on) { dr.classList.toggle('open', on); open.setAttribute('aria-expanded', on ? 'true' : 'false'); d.body.style.overflow = on ? 'hidden' : ''; if (on) close.focus(); else open.focus(); };
    open.addEventListener('click', function () { set(true); });
    close.addEventListener('click', function () { set(false); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && dr.classList.contains('open')) set(false); });
  }

  function cards() {
    [].forEach.call(d.querySelectorAll('.card, .lux-card'), function (c) {
      c.addEventListener('pointermove', function (e) { var r = c.getBoundingClientRect(); c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px'); });
    });
  }

  function reveal() {
    var splits = d.querySelectorAll('.split');
    [].forEach.call(splits, function (el) {
      // wrap words for a line-by-line rise, keeping inner spans (gold italic) intact
      var walk = function (node) {
        [].slice.call(node.childNodes).forEach(function (n) {
          if (n.nodeType === 3) {
            var frag = d.createDocumentFragment();
            n.textContent.split(/(\s+)/).forEach(function (t) {
              if (!t) return;
              if (/^\s+$/.test(t)) { frag.appendChild(d.createTextNode(t)); return; }
              var wd = d.createElement('span'); wd.className = 'w'; var inner = d.createElement('span'); inner.textContent = t; wd.appendChild(inner); frag.appendChild(wd);
            });
            n.parentNode.replaceChild(frag, n);
          } else if (n.nodeType === 1 && !n.classList.contains('w')) walk(n);
        });
      };
      if (!reduce) walk(el);
      [].forEach.call(el.querySelectorAll('.w>span'), function (s, i) { s.style.transitionDelay = (i * 0.045) + 's'; });
    });
    var els = d.querySelectorAll('.rv, .split');
    if (reduce || !('IntersectionObserver' in w)) { [].forEach.call(els, function (e) { e.classList.add('in'); }); return; }
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    [].forEach.call(els, function (e) { io.observe(e); });
    // inner pages: sections rise in too
    [].forEach.call(d.querySelectorAll('.v4-wrap > section'), function (s, i) { if (i) { s.classList.add('rv'); io.observe(s); } });
  }

  function counters() {
    if (reduce || !('IntersectionObserver' in w)) return;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return; io.unobserve(e.target);
        var el = e.target, to = +el.getAttribute('data-count'), suf = el.getAttribute('data-suffix') || '', st = 0;
        (function step(ts) { st = st || ts; var k = Math.min(1, (ts - st) / 1500); el.textContent = Math.round(to * (1 - Math.pow(1 - k, 3))) + suf; if (k < 1) requestAnimationFrame(step); })(performance.now());
      });
    }, { threshold: 0.6 });
    [].forEach.call(d.querySelectorAll('.v4-home [data-count]'), function (n) { io.observe(n); });
  }

  function videos() {
    var vs = d.querySelectorAll('.v4-home video[data-lazy-autoplay]');
    if (!vs.length || !('IntersectionObserver' in w)) return;
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { var v = e.target; if (e.isIntersecting) { v.preload = 'auto'; var p = v.play(); if (p && p.catch) p.catch(function () {}); } else if (!v.paused && v.muted) v.pause(); }); }, { rootMargin: '200px 0px' });
    [].forEach.call(vs, function (v) { io.observe(v); });
  }

  function forms() {
    [].forEach.call(d.querySelectorAll('form[data-endpoint]'), function (f) {
      f.addEventListener('submit', function (e) {
        e.preventDefault();
        var b = f.querySelector('button[type=submit]'); if (!b || b.disabled) return;
        var t = b.textContent; b.disabled = true; b.textContent = 'Sending...';
        var old = f.querySelector('[data-form-msg]'); if (old) old.remove();
        var msg = function (txt, ok) { var m = d.createElement('p'); m.setAttribute('data-form-msg', ''); m.setAttribute('role', 'status'); m.className = 'full'; m.style.cssText = 'margin:0;font-size:15px;color:' + (ok ? '#F6E3B4' : '#E8A0A0'); m.textContent = txt; f.appendChild(m); };
        fetch(f.getAttribute('data-endpoint'), { method: 'POST', body: new FormData(f), headers: { Accept: 'application/json' } })
          .then(function (r) { if (!r.ok) throw new Error(r.status); msg(f.getAttribute('data-success') || 'Thank you. We received your message.', true); f.dispatchEvent(new CustomEvent('lmg:form-success', { bubbles: true })); f.reset(); b.textContent = 'Sent'; })
          .catch(function () { b.disabled = false; b.textContent = t; msg('Something went wrong. Please call or text (720) 615-8162 and our team will help right away.', false); });
      });
    });
  }

  function cursor() {
    var c = d.createElement('div'); c.className = 'cursor4'; c.setAttribute('aria-hidden', 'true'); d.body.appendChild(c);
    var x = -100, y = -100, cx = x, cy = y, run = false;
    w.addEventListener('pointermove', function (e) {
      x = e.clientX; y = e.clientY; c.classList.add('on');
      var t = e.target.closest && e.target.closest('a,button,summary,input,select,textarea,label');
      c.classList.toggle('lock', !!t);
      if (!run) { run = true; (function loop() { cx += (x - cx) * 0.2; cy += (y - cy) * 0.2; c.style.transform = 'translate3d(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px,0)'; requestAnimationFrame(loop); })(); }
    }, { passive: true });
    d.documentElement.addEventListener('pointerleave', function () { c.classList.remove('on'); });
  }
})();
