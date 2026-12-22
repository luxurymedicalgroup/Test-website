/* STRIP particle figure: the violet dots from the logo, in 3D.
   <canvas data-figure="face,film,helix"> cycles through the named shapes; the pointer pushes the dots apart.
   Plain canvas, no library. Draws one still frame when reduced motion is on; stops when off screen. */
(() => {
  const canvases = [...document.querySelectorAll('canvas[data-figure]')];
  if (!canvases.length) return;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const N = innerWidth < 760 ? 620 : 1050, TAU = Math.PI * 2;
  const rnd = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

  /* every shape: point i of N -> [x, y, z, gold 0..1], inside a unit-ish box */
  const shapes = {
    sphere(i) { const y = 1 - 2 * (i + .5) / N, r = Math.sqrt(1 - y * y), a = i * 2.39996; return [Math.cos(a) * r * .92, y * .92, Math.sin(a) * r * .92, i % 9 === 0 ? 1 : 0]; },
    film(i) { const u = rnd(i) * 2 - 1, v = rnd(i + 5000) * 2 - 1, edge = i % 5 === 0;
      const x = edge ? Math.sign(u) * .42 : u * .42, t = edge && i % 10 === 0 ? Math.sign(v) : v;
      return [x + Math.sin(t * 1.7) * .22, t * .98, Math.sin(t * 2.6) * .34, edge ? 1 : 0]; },
    helix(i) { const t = i / N; if (i % 6 === 0) { const s = Math.floor(t * 22) / 22, a = s * TAU * 2.1, k = rnd(i) * 2 - 1; return [Math.cos(a) * .5 * k, (s - .5) * 2, Math.sin(a) * .5 * k, 1]; }
      const a = t * TAU * 2.1 + (i % 2 ? Math.PI : 0); return [Math.cos(a) * .52 + (rnd(i) - .5) * .06, (t - .5) * 2, Math.sin(a) * .52 + (rnd(i + 99) - .5) * .06, 0]; },
    tablet(i) { const a = i * 2.39996, r = Math.sqrt((i % (N / 2)) / (N / 2)) * .86, rim = i % 4 === 0;
      if (rim) return [Math.cos(a) * .88, (rnd(i) - .5) * .4, Math.sin(a) * .88, 1];
      return [Math.cos(a) * r, (i < N / 2 ? 1 : -1) * (.2 + .1 * Math.sqrt(1 - r * r)), Math.sin(a) * r, 0]; },
    cells(i) { const c = i % 7, a = c * TAU / 6, cx = c === 6 ? 0 : Math.cos(a) * .62, cy = c === 6 ? 0 : Math.sin(a) * .62;
      const y = 1 - 2 * rnd(i), r = Math.sqrt(1 - y * y), b = rnd(i + 777) * TAU; return [cx + Math.cos(b) * r * .29, cy + y * .29, Math.sin(b) * r * .29, c === 6 ? 1 : 0]; }
  };

  canvases.forEach(cv => {
    const ctx = cv.getContext('2d'), names = cv.dataset.figure.split(',').filter(n => shapes[n]);
    const target = names.map(n => Array.from({ length: N }, (_, i) => shapes[n](i)));
    const pts = target[0].map(p => p.slice());
    let w = 0, h = 0, k = 0, on = false, last = 0, since = 0, spin = .5, mx = 9, my = 9;
    const size = () => { const r = cv.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2); w = r.width; h = r.height; cv.width = w * d; cv.height = h * d; ctx.setTransform(d, 0, 0, d, 0, 0); draw(); };
    function draw() {
      const s = Math.min(w, h) * .4, cs = Math.cos(spin), sn = Math.sin(spin), tl = .22, ct = Math.cos(tl), st = Math.sin(tl);
      ctx.clearRect(0, 0, w, h);
      for (let i = 0; i < N; i++) {
        const [px, py, pz, g] = pts[i], x = px * cs + pz * sn, z0 = pz * cs - px * sn, y = py * ct - z0 * st, z = py * st + z0 * ct;
        const f = 2.9 / (2.9 - z); let sx = w / 2 + x * s * f, sy = h / 2 + y * s * f;
        const dx = sx / w - mx, dy = sy / h - my, d2 = dx * dx + dy * dy;
        if (d2 < .02) { const q = (.02 - d2) * 900; sx += dx * q; sy += dy * q; }
        const near = (z + 1.1) / 2.2, rad = Math.max(.7, (1 + rnd(i + 31) * 2.3) * f * (s / 180));
        ctx.globalAlpha = Math.max(.1, Math.min(1, .16 + near * .84));
        ctx.fillStyle = g > .5 ? '#F2CC7C' : near > .72 ? '#CDB0FF' : '#8E62D9';
        ctx.beginPath(); ctx.arc(sx, sy, rad, 0, TAU); ctx.fill();
      }
      ctx.globalAlpha = 1;
    }
    function tick(t) {
      if (!on) return;
      const dt = Math.min(50, t - (last || t)); last = t; spin += dt * .00028; since += dt;
      if (since > 5200 && target.length > 1) { since = 0; k = (k + 1) % target.length; }
      const e = 1 - Math.pow(.0022, dt / 1000 * (.55));
      for (let i = 0; i < N; i++) { const a = pts[i], b = target[k][i], q = e * (.6 + rnd(i) * .8); for (let j = 0; j < 4; j++) a[j] += (b[j] - a[j]) * Math.min(1, q); }
      draw(); requestAnimationFrame(tick);
    }
    addEventListener('resize', size); size();
    if (still) return;
    cv.addEventListener('pointermove', e => { const r = cv.getBoundingClientRect(); mx = (e.clientX - r.left) / r.width; my = (e.clientY - r.top) / r.height; });
    cv.addEventListener('pointerleave', () => { mx = my = 9; });
    new IntersectionObserver(([e]) => { const was = on; on = e.isIntersecting; if (on && !was) { last = 0; requestAnimationFrame(tick); } }).observe(cv);
  });
})();
