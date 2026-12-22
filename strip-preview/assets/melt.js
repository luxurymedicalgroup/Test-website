/* The strip dissolving under scroll. The film is drawn as a grid of tiles; past the halfway point each tile lets go,
   turns into a dot and sinks into the glow. Canvas only. Reduced motion gets one still frame. */
(() => {
  const sec = document.querySelector('.melt'); if (!sec) return;
  const cv = sec.querySelector('canvas'), ctx = cv.getContext('2d'), steps = [...sec.querySelectorAll('.msteps li')], still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const C = 40, R = 60, TW = 480, TH = 720, rnd = i => { const x = Math.sin(i * 91.7 + 47.3) * 24634.63; return x - Math.floor(x); }, cl = x => Math.max(0, Math.min(1, x)), ez = x => x * x * (3 - 2 * x);
  const tex = document.createElement('canvas'); tex.width = TW; tex.height = TH;
  function paintTex() {
    const t = tex.getContext('2d'), g = t.createLinearGradient(0, 0, TW, TH); [[0, '#E2CCFF'], [.3, '#9A5CF7'], [.55, '#CDA9FF'], [.8, '#7A33E8'], [1, '#4E17AE']].forEach(s => g.addColorStop(...s));
    t.fillStyle = g; t.fillRect(0, 0, TW, TH); t.fillStyle = 'rgba(255,255,255,.16)'; t.beginPath(); t.moveTo(60, 0); t.lineTo(210, 0); t.lineTo(110, TH); t.lineTo(0, TH); t.lineTo(0, 300); t.fill();
    t.strokeStyle = 'rgba(255,255,255,.65)'; t.lineWidth = 5; t.strokeRect(2, 2, TW - 4, TH - 4); t.fillStyle = 'rgba(255,255,255,.92)'; t.font = '54px Michroma, sans-serif'; t.textAlign = 'center'; try { t.letterSpacing = '12px'; } catch (_) {} t.fillText('STRIP', TW / 2 + 6, TH / 2 + 18);
  }
  let w, h, p = 0, goal = 0, on = false;
  const size = () => { const r = cv.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 1.75); w = r.width; h = r.height; cv.width = w * d; cv.height = h * d; ctx.setTransform(d, 0, 0, d, 0, 0); read(); if (still) p = .5; draw(0); };
  const read = () => { const r = sec.getBoundingClientRect(); goal = cl(-r.top / Math.max(1, r.height - innerHeight)); };
  function draw(time) {
    const wide = w > 860, H = Math.min(h * (wide ? .56 : .27), 520), W = H * 2 / 3, cx = wide ? w * .73 : w * .5, ease = ez(cl(p / .32)), floor = h * (wide ? .8 : .405);
    const cy = (wide ? h * .46 : h * .25) - (1 - ease) * h * .34, turn = (1 - ease) * 1.1 + Math.sin(time * .0006) * .09, tilt = -.12 + (1 - ease) * .5, gone = cl((p - .42) / .5);
    ctx.clearRect(0, 0, w, h);
    const glow = ctx.createRadialGradient(cx, floor, 0, cx, floor, W * 1.7); const a = .3 + ease * .25 + gone * .25; glow.addColorStop(0, `rgba(150,80,255,${a})`); glow.addColorStop(.45, `rgba(110,30,230,${a * .4})`); glow.addColorStop(1, 'rgba(110,30,230,0)');
    ctx.save(); ctx.translate(0, floor * .72); ctx.scale(1, .28); ctx.fillStyle = glow; ctx.fillRect(cx - W * 2, floor - W * 2, W * 4, W * 4); ctx.restore();
    const cs = Math.cos(turn), tw = TW / C, th = TH / R, pw = W / C, ph = H / R;
    const bend = (u, v) => Math.sin(v * 3.2 + time * .0009) * .09 + Math.sin(u * 3 + 1) * .03;
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(tilt);
    if (!gone) { const L = 260; for (let j = 0; j < L; j++) { const v = (j + .5) / L - .5; ctx.drawImage(tex, 0, j / L * TH, TW, TH / L, (bend(0, v) - .5) * W * cs, v * H - H / L / 2, W * cs, H / L + .8); } }
    else for (let j = 0; j < R; j++) for (let i = 0; i < C; i++) {
      const n = j * C + i, k = rnd(n), u = (i + .5) / C - .5, v = (j + .5) / R - .5, t = cl((gone * 1.35 - (k * .55 + (.5 - v) * .45)) / .35);
      if (t >= 1) continue;
      let x = (u + bend(0, v)) * W * cs, y = v * H;
      if (t > 0) { const e = t * t; x += Math.sin(k * 40 + t * 5) * W * .16 * t + (rnd(n + 9) - .5) * W * .5 * e; y += (floor - cy - y) * e - Math.sin(t * Math.PI) * H * .05 * k; ctx.globalAlpha = 1 - e * .85; ctx.fillStyle = k > .92 ? '#F2CC7C' : k > .45 ? '#C9A2FF' : '#8B46F5'; ctx.beginPath(); ctx.arc(x, y, pw * .62 * (1 - t * .65), 0, 6.283); ctx.fill(); }
      else { ctx.globalAlpha = 1; ctx.drawImage(tex, i * tw, j * th, tw, th, x - pw * cs / 2 - .4, y - ph / 2 - .4, pw * cs + .9, ph + .9); }
    }
    ctx.restore();
    ctx.globalAlpha = 1; const s = p < .3 ? 0 : p < .45 ? 1 : 2; steps.forEach((li, i) => li.classList.toggle('on', still || i === s));
  }
  const tick = t => { if (!on) return; p += (goal - p) * .14; draw(t); requestAnimationFrame(tick); };
  addEventListener('scroll', read, { passive: true }); addEventListener('resize', size);
  (document.fonts ? document.fonts.load('54px Michroma', 'STRIP') : Promise.resolve()).catch(() => {}).then(() => { paintTex(); size(); });
  if (!still) new IntersectionObserver(([e]) => { const was = on; on = e.isIntersecting; if (on && !was) requestAnimationFrame(tick); }).observe(sec);
})();
