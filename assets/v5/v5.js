/*
 * Luxury Medical Group design v5 "Flow": interface motion + lazy 3D liquid-gold silk.
 * The page is complete without this file. It adds motion, the menu drawer and the 3D layer.
 * 3D loads after the page has finished loading, and only on capable devices.
 *   ?3d=off  force the still image       ?3d=on  skip the device checks
 */
(function () {
  var d = document, w = window, html = d.documentElement;
  var me = d.currentScript || d.querySelector('script[src*="v5.js"]');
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
  html.classList.add(full ? 'v5-3d' : 'v5-static');

  function ready(fn) { if (d.readyState !== 'loading') Promise.resolve().then(fn); else d.addEventListener('DOMContentLoaded', fn); }
  var each = function (sel, fn, root) { [].forEach.call((root || d).querySelectorAll(sel), fn); };

  // per-page colour of the silk: negative = rose gold, 0 = gold, positive = champagne / pale
  var HUES = { 'medical-weight-loss': -0.25, 'injury-recovery': 0.3, performance: -0.4, 'memberships-pricing': 0.1,
    'first-responders': -0.15, 'peptide-library': 0.35, learn: 0.2, locations: 0.05, about: -0.3, partners: 0.25,
    'hormone-support': -0.35, 'patient-tools': 0.4, 'eligibility-quiz': -0.2, 'membership-experience': -0.3,
    'glp-1-strength-guide': -0.4, faq: 0.15 };
  var MOODS = ['calm', 'flow', 'silk', 'deep', 'surge'];

  function route() {
    var root = new URL(base, location.href).pathname, p = location.pathname;
    return (p.indexOf(root) === 0 ? p.slice(root.length) : p.replace(/^\//, '')).split('/')[0].replace(/\.html$/, '');
  }

  ready(function () {
    var body = d.body;
    var stage = d.createElement('div'); stage.className = 'stage4'; stage.setAttribute('aria-hidden', 'true');
    stage.style.setProperty('--still', 'url("' + new URL('still.webp', me.src).href + '")');
    body.insertBefore(stage, body.firstChild);

    // inner pages: page wrapper turns transparent, sections take turns setting the silk's mood
    var wrap = body.querySelector(':scope > div[style*="background: #07070A"]');
    if (wrap) wrap.classList.add('v4-wrap');
    if (!d.querySelector('[data-mood]')) {
      each('.v4-wrap > section, main > section', function (s, i) { s.setAttribute('data-mood', MOODS[i % MOODS.length]); });
    }

    menu(); reveal(); words(); counters(); videos(); hscroll(); timeline();
    if (body.classList.contains('v5-home')) forms();
    if (!reduce && fine) { cursor(); magnets(); }

    if (!full) return;
    var go = function () {
      import(new URL('silk.min.js', me.src).href).then(function (m) {
        m.start(stage, { mobile: !fine || w.innerWidth < 900, theme: HUES[route()] || 0 });
      }).catch(function (e) { html.classList.remove('v5-3d'); html.classList.add('v5-static'); if (w.console) console.warn('LMG 3D off:', e); });
    };
    var idle = function () { (w.requestIdleCallback || function (f) { setTimeout(f, 200); })(go, { timeout: 2500 }); };
    if (d.readyState === 'complete') idle(); else w.addEventListener('load', idle);
  });

  // one rAF-throttled scroll loop shared by the scroll effects
  var subs = [], queued = false;
  function onScroll(fn) {
    subs.push(fn);
    if (subs.length > 1) return;
    var run = function () { queued = false; for (var i = 0; i < subs.length; i++) subs[i](); };
    var req = function () { if (!queued) { queued = true; requestAnimationFrame(run); } };
    w.addEventListener('scroll', req, { passive: true }); w.addEventListener('resize', req);
    req();
  }

  function menu() {
    var dr = d.getElementById('drawer'), open = d.querySelector('.hd .menu');
    if (!dr || !open) return;
    var close = dr.querySelector('.drawer-x');
    var set = function (on) { dr.classList.toggle('open', on); open.setAttribute('aria-expanded', on ? 'true' : 'false'); d.body.style.overflow = on ? 'hidden' : ''; if (on) close.focus(); else open.focus(); };
    open.addEventListener('click', function () { set(true); });
    close.addEventListener('click', function () { set(false); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && dr.classList.contains('open')) set(false); });
  }

  function reveal() {
    each('.split', function (el) {
      // wrap words for a rise-in, keeping inner spans (flowing gold) intact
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
      each('.w>span', function (s, i) { s.style.transitionDelay = (i * 0.05) + 's'; }, el);
    });
    var els = d.querySelectorAll('.rv, .split');
    if (reduce || !('IntersectionObserver' in w)) { [].forEach.call(els, function (e) { e.classList.add('in'); }); return; }
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    [].forEach.call(els, function (e) { io.observe(e); });
    each('.v4-wrap > section', function (s, i) { if (i) { s.classList.add('rv'); io.observe(s); } });
  }

  // the answer paragraph lights up word by word as it scrolls through the screen
  function words() {
    var el = d.querySelector('[data-words]');
    if (!el || reduce) return;
    var txt = el.textContent.trim(); el.textContent = '';
    var ws = txt.split(/\s+/).map(function (t, i, a) {
      var s = d.createElement('span'); s.className = 'wd'; s.textContent = t; el.appendChild(s);
      if (i < a.length - 1) el.appendChild(d.createTextNode(' '));
      if (/\$|Denver|physician-led|telehealth|weekly/i.test(t)) s.setAttribute('data-hot', '');
      return s;
    });
    onScroll(function () {
      var r = el.getBoundingClientRect(), vh = w.innerHeight;
      var k = Math.max(0, Math.min(1, (vh * 0.85 - r.top) / (r.height + vh * 0.35)));
      var n = Math.round(k * ws.length);
      for (var i = 0; i < ws.length; i++) { var on = i < n; ws[i].classList.toggle('lit', on); ws[i].classList.toggle('hot', on && ws[i].hasAttribute('data-hot')); }
    });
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
    each('.v5-home [data-count]', function (n) { io.observe(n); });
  }

  function videos() {
    var vs = d.querySelectorAll('.v5-home video[data-lazy-autoplay]');
    if (!vs.length || !('IntersectionObserver' in w)) return;
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { var v = e.target; if (e.isIntersecting) { v.preload = 'auto'; var p = v.play(); if (p && p.catch) p.catch(function () {}); } else if (!v.paused && v.muted) v.pause(); }); }, { rootMargin: '200px 0px' });
    [].forEach.call(vs, function (v) { io.observe(v); });
  }

  // programs: vertical scroll drives a sideways track (desktop only; mobile swipes natively)
  function hscroll() {
    var sec = d.querySelector('.hscroll'); if (!sec) return;
    var track = sec.querySelector('.hs-track'), bar = sec.querySelector('.hs-bar i');
    var wide = function () { return !reduce && w.innerWidth > 900; };
    var dist = 0;
    var size = function () {
      if (!wide()) { sec.style.height = ''; track.style.transform = ''; return; }
      dist = Math.max(0, track.scrollWidth - w.innerWidth);
      sec.style.height = (w.innerHeight + dist) + 'px';
    };
    size(); w.addEventListener('resize', size); w.addEventListener('load', size);
    onScroll(function () {
      if (!wide()) return;
      var r = sec.getBoundingClientRect(), k = Math.max(0, Math.min(1, -r.top / Math.max(1, r.height - w.innerHeight)));
      track.style.transform = 'translate3d(' + (-k * dist).toFixed(1) + 'px,0,0)';
      if (bar) bar.style.width = (k * 100).toFixed(1) + '%';
    });
  }

  // process: a glowing line fills down the timeline and lights each step
  function timeline() {
    var tl = d.querySelector('.tl'); if (!tl) return;
    var lis = tl.querySelectorAll('li');
    onScroll(function () {
      var r = tl.getBoundingClientRect(), mid = w.innerHeight * 0.6;
      var h = reduce ? r.height - 20 : Math.max(0, Math.min(r.height - 20, mid - r.top));
      tl.style.setProperty('--fill', h + 'px');
      [].forEach.call(lis, function (li) { li.classList.toggle('on', reduce || li.getBoundingClientRect().top + 40 < mid); });
    });
  }

  function magnets() {
    each('[data-mag], .hd .btn-gold', function (b) {
      b.addEventListener('pointermove', function (e) {
        var r = b.getBoundingClientRect(), x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height / 2;
        b.style.transform = 'translate3d(' + (x * 0.22).toFixed(1) + 'px,' + (y * 0.3).toFixed(1) + 'px,0)';
      });
      b.addEventListener('pointerleave', function () { b.style.transform = ''; });
    });
  }

  function forms() {
    each('form[data-endpoint]', function (f) {
      f.addEventListener('submit', function (e) {
        e.preventDefault();
        var b = f.querySelector('button[type=submit]'); if (!b || b.disabled) return;
        var t = b.textContent; b.disabled = true; b.textContent = 'Sending...';
        var old = f.querySelector('[data-form-msg]'); if (old) old.remove();
        var msg = function (txt, ok) { var m = d.createElement('p'); m.setAttribute('data-form-msg', ''); m.setAttribute('role', 'status'); m.className = 'full'; m.style.cssText = 'margin:0;font-size:15px;color:' + (ok ? '#FFE7B3' : '#E8A0A0'); m.textContent = txt; f.appendChild(m); };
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
      if (!run) { run = true; (function loop() { cx += (x - cx) * 0.22; cy += (y - cy) * 0.22; c.style.transform = 'translate3d(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px,0)'; requestAnimationFrame(loop); })(); }
    }, { passive: true });
    d.documentElement.addEventListener('pointerleave', function () { c.classList.remove('on'); });
  }
})();
