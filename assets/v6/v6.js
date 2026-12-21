/*
 * Luxury Medical Group design v6 (inner pages): matches the v6 homepage.
 * Menu, scroll progress, reveals, and the top-of-page gold particle sphere + grid floor
 * (2D canvas, no WebGL). The page is complete without this file.
 */
(function () {
  var d = document, w = window;
  var reduce = w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var each = function (sel, fn, root) { [].forEach.call((root || d).querySelectorAll(sel), fn); };
  function ready(fn) { if (d.readyState !== 'loading') Promise.resolve().then(fn); else d.addEventListener('DOMContentLoaded', fn); }

  ready(function () {
    var body = d.body;
    var wrap = body.querySelector(':scope > div[style*="background: #07070A"]');
    if (wrap) wrap.classList.add('v4-wrap');
    menu(); progress(); reveal(); fx();
  });

  function menu() {
    var hdr = d.getElementById('v6hdr'); if (!hdr) return;
    var btn = hdr.querySelector('.v6-menu');
    var set = function (on) { hdr.classList.toggle('open', on); btn.setAttribute('aria-expanded', on ? 'true' : 'false'); btn.textContent = on ? '×' : '≡'; };
    btn.addEventListener('click', function () { set(!hdr.classList.contains('open')); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
    each('#v6links a', function (a) { a.addEventListener('click', function () { set(false); }); });
  }

  function progress() {
    var pb = d.querySelector('.v6-prog'); if (!pb) return;
    var q = false;
    w.addEventListener('scroll', function () {
      if (q) return; q = true;
      requestAnimationFrame(function () { q = false; var h = d.documentElement, m = h.scrollHeight - h.clientHeight; pb.style.width = (m > 0 ? h.scrollTop / m * 100 : 0) + '%'; });
    }, { passive: true });
  }

  function reveal() {
    var els = [].slice.call(d.querySelectorAll('.v4-wrap > section')).slice(1);
    if (reduce || !('IntersectionObserver' in w)) return;
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { threshold: 0.08 });
    els.forEach(function (el) { el.classList.add('rv'); io.observe(el); });
  }

  // gold particle sphere with an orbiting helix ring, over a moving grid floor (same as the homepage)
  function fx() {
    var box = d.createElement('div'); box.className = 'v6-fx'; box.setAttribute('aria-hidden', 'true');
    box.innerHTML = '<div class="floor"></div><canvas></canvas>';
    d.body.insertBefore(box, d.body.firstChild);
    var c = box.querySelector('canvas'), x = c.getContext('2d'); if (!x) return;
    var W, H, dpr = Math.min(w.devicePixelRatio || 1, 2), pts = [], helix = [], mx = 0, my = 0, T = 0, vis = true;
    function size() { W = c.clientWidth; H = c.clientHeight; c.width = W * dpr; c.height = H * dpr; x.setTransform(dpr, 0, 0, dpr, 0, 0); }
    size(); w.addEventListener('resize', size);
    var N = W < 700 ? 420 : 900, g = Math.PI * (3 - Math.sqrt(5));
    for (var i = 0; i < N; i++) { var y = 1 - (i / (N - 1)) * 2, r = Math.sqrt(1 - y * y), t = g * i; pts.push([Math.cos(t) * r, y, Math.sin(t) * r]); }
    for (var j = 0; j < 120; j++) helix.push([j / 120 * Math.PI * 6, j % 2]);
    w.addEventListener('mousemove', function (e) { mx = e.clientX / W - 0.5; my = e.clientY / H - 0.5; }, { passive: true });
    if ('IntersectionObserver' in w) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; if (vis) requestAnimationFrame(frame); }).observe(box);
    d.addEventListener('visibilitychange', function () { if (!d.hidden && vis) requestAnimationFrame(frame); });
    function frame() {
      if (!vis || d.hidden) return;
      T += reduce ? 0 : 0.0035; x.clearRect(0, 0, W, H);
      var mobile = W < 800, cx = mobile ? W * 0.86 : W * 0.8, cy = mobile ? H * 0.16 : H * 0.42, R = Math.min(W, H) * (mobile ? 0.36 : 0.3);
      var ry = T + mx * 0.6, rx = 0.35 + my * 0.4, cy1 = Math.cos(ry), sy1 = Math.sin(ry), cx1 = Math.cos(rx), sx1 = Math.sin(rx), br = 1 + Math.sin(T * 3) * 0.015;
      for (var i = 0; i < pts.length; i++) {
        var p = pts[i], wob = 1 + 0.06 * Math.sin(p[1] * 6 + T * 4) * Math.cos(p[0] * 5);
        var X = p[0] * wob, Y = p[1] * wob, Z = p[2] * wob;
        var x1 = X * cy1 - Z * sy1, z1 = X * sy1 + Z * cy1, y1 = Y * cx1 - z1 * sx1, z2 = Y * sx1 + z1 * cx1;
        var s = R * br / (1.9 - z2 * 0.6), a = (z2 + 1) / 2;
        x.fillStyle = 'rgba(' + (200 + 55 * a | 0) + ',' + (160 + 63 * a | 0) + ',' + (92 + 74 * a | 0) + ',' + (0.22 + a * 0.78) + ')';
        var sz = 0.7 + a * 1.7; x.fillRect(cx + x1 * s, cy + y1 * s, sz, sz);
      }
      for (var k = 0; k < helix.length; k++) {
        var h = helix[k], ang = h[0] / 3 + T * 2, rr = R * 1.35, off = (h[1] ? 1 : -1) * R * 0.09 * Math.sin(h[0] * 2 + T * 6);
        var X2 = Math.cos(ang) * rr, Z2 = Math.sin(ang) * rr, yy = off * Math.cos(1.15) - Z2 * Math.sin(1.15), zz = off * Math.sin(1.15) + Z2 * Math.cos(1.15);
        var aa = (zz / rr + 1) / 2; x.beginPath(); x.arc(cx + X2, cy + yy, 0.8 + aa * 1.8, 0, 7); x.fillStyle = 'rgba(243,223,166,' + (0.08 + aa * 0.6) + ')'; x.fill();
      }
      var gr = x.createRadialGradient(cx, cy, 0, cx, cy, R * 1.1); gr.addColorStop(0, 'rgba(201,164,92,.18)'); gr.addColorStop(1, 'rgba(201,164,92,0)'); x.fillStyle = gr; x.beginPath(); x.arc(cx, cy, R * 1.1, 0, 7); x.fill();
      if (!reduce) requestAnimationFrame(frame);
    }
    frame();
  }
})();
