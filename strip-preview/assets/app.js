const ROOT = document.documentElement.dataset.root || '';
/* STRIP — site behaviour. No framework; every feature checks for its own markup and does nothing if absent. */
(function () {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const D = window.STRIP || { products: [], compounds: [] };
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.remove('no-js');
  addEventListener('load', () => document.body.classList.add('loaded'));

  /* referral: remember ?ref=CODE for 60 days (same convention as the 4Paws site) */
  try { const m = location.search.match(/[?&]ref=([A-Za-z0-9-]{3,24})/); if (m) { const c = m[1].toUpperCase(); localStorage.setItem('st_ref', c); document.cookie = `st_ref=${c}; Path=/; Max-Age=${60 * 86400}; SameSite=Lax`; } } catch (_) {}
  const ref = () => { try { return localStorage.getItem('st_ref') || ''; } catch (_) { return ''; } };

  /* nav: solid on scroll, mobile drawer */
  const nav = $('.nav');
  if (nav) {
    const onS = () => nav.classList.toggle('solid', scrollY > 30); addEventListener('scroll', onS, { passive: true }); onS();
    const btn = $('.menu-btn', nav), drawer = $('.drawer');
    btn && btn.addEventListener('click', () => { const o = nav.classList.toggle('open'); btn.setAttribute('aria-expanded', o); document.body.style.overflow = o ? 'hidden' : ''; });
    drawer && drawer.addEventListener('click', e => { if (e.target.closest('a')) { nav.classList.remove('open'); btn.setAttribute('aria-expanded', false); document.body.style.overflow = ''; } });
  }

  /* reveal on scroll */
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: .08 });
  $$('.rv').forEach(el => io.observe(el));

  /* sticky mobile CTA after the hero */
  const mcta = $('.mcta');
  if (mcta) { const hero = $('.hero, .pdp'); const f = () => mcta.classList.toggle('show', !hero || hero.getBoundingClientRect().bottom < 0); addEventListener('scroll', f, { passive: true }); f(); }

  /* ── peel sequence: scroll scrubs through pre-rendered frames ── */
  const peel = $('.peel');
  if (peel) {
    const N = +peel.dataset.frames, cv = $('canvas', peel), ctx = cv.getContext('2d'), steps = $$('.peel-steps li', peel), bar = $('.peel-bar i', peel);
    const frames = []; let loaded = 0, last = -1, started = false;
    const size = () => { const r = cv.getBoundingClientRect(), dpr = Math.min(devicePixelRatio, 2); cv.width = r.width * dpr; cv.height = r.height * dpr; last = -1; draw(); };
    function load() { if (started) return; started = true;
      for (let i = 0; i < N; i++) { const im = new Image(); im.decoding = 'async'; im.src = `${ROOT}img/peel/${String(i).padStart(2, '0')}.webp`; im.onload = () => { loaded++; if (i === 0 || loaded === N) draw(); }; frames[i] = im; } }
    function progress() { const r = peel.getBoundingClientRect(), span = r.height - innerHeight; return span > 0 ? Math.min(1, Math.max(0, -r.top / span)) : 1; }
    function draw() {
      const stacked = matchMedia('(max-width:900px)').matches;
      const p = stacked ? (reduce ? 1 : Math.min(1, Math.max(0, 1 - (cv.getBoundingClientRect().top - innerHeight * .15) / (innerHeight * .6)))) : progress();
      const i = Math.round(p * (N - 1));
      if (bar) bar.style.width = (p * 100).toFixed(1) + '%';
      steps.forEach((li, k) => li.classList.toggle('on', stacked || p >= k / steps.length - .02));
      if (i === last) return; const im = frames[i]; if (!im || !im.complete || !im.naturalWidth) return;
      last = i; ctx.clearRect(0, 0, cv.width, cv.height); ctx.drawImage(im, 0, 0, cv.width, cv.height);
    }
    new IntersectionObserver(([e]) => { if (e.isIntersecting) load(); }, { rootMargin: '600px' }).observe(peel);
    addEventListener('scroll', () => requestAnimationFrame(draw), { passive: true }); addEventListener('resize', size); size();
  }

  /* ── finder: tap a goal, matching formulations light up ── */
  const finder = $('#finder');
  if (finder) {
    const grid = $('#products'), out = $('#finderOut');
    finder.addEventListener('click', e => {
      const c = e.target.closest('.chip'); if (!c) return;
      const on = c.getAttribute('aria-pressed') !== 'true';
      $$('.chip', finder).forEach(x => x.setAttribute('aria-pressed', 'false'));
      c.setAttribute('aria-pressed', on);
      grid.classList.toggle('filtering', on);
      const hits = [];
      $$('.pcard', grid).forEach(card => { const m = on && card.dataset.goals.split(' ').includes(c.dataset.goal); card.classList.toggle('match', m); if (m) hits.push(card.dataset.name); });
      if (out) out.textContent = on ? `${hits.length === 1 ? 'Formulation' : 'Formulations'} for ${c.textContent.toLowerCase()}: ${hits.join(', ')}.` : '';
    });
  }

  /* ── compound explorer ── */
  const ex = $('#explorer');
  if (ex) {
    const panel = $('.ex-panel', ex), tabs = $$('.ex-tab', ex);
    const show = id => {
      const c = D.compounds.find(x => x.id === id); if (!c) return;
      tabs.forEach(t => t.setAttribute('aria-selected', t.dataset.id === id));
      const ins = D.products.filter(p => p.inside.some(i => i.id === id));
      panel.innerHTML = `<div class="in"><div class="code" aria-hidden="true">${c.code}</div><div class="kind">${c.kind}</div><h3>${c.name}</h3><p>${c.about}</p>
        <dl><dt>Class</dt><dd>${c.cls}</dd><dt>Found in</dt><dd>${ins.map(p => `<a href="${ROOT}products/${p.id}/">${p.name}</a> · ${p.inside.find(i => i.id === id).amt}`).join('<br>')}</dd></dl></div>`;
    };
    ex.addEventListener('click', e => { const t = e.target.closest('.ex-tab'); if (t) show(t.dataset.id); });
    ex.addEventListener('keydown', e => { const i = tabs.indexOf(document.activeElement); if (i < 0 || !/Arrow(Up|Down|Left|Right)/.test(e.key)) return; e.preventDefault(); const n = tabs[(i + (/Down|Right/.test(e.key) ? 1 : tabs.length - 1)) % tabs.length]; n.focus(); show(n.dataset.id); });
    show(tabs[0].dataset.id);
  }

  /* ── carton label decoder ── */
  const dec = $('#decoder');
  if (dec) {
    const hots = $$('.hot', dec), items = $$('.legend li', dec), legend = $('.legend', dec);
    const pick = n => { const same = hots[n].getAttribute('aria-pressed') === 'true';
      hots.forEach((h, i) => h.setAttribute('aria-pressed', !same && i === n)); items.forEach((li, i) => li.classList.toggle('on', !same && i === n)); legend.classList.toggle('focus', !same); };
    hots.forEach((h, i) => h.addEventListener('click', () => pick(i)));
    items.forEach((li, i) => li.addEventListener('click', () => pick(i)));
  }

  /* ── drag-to-turn carton (product pages) ── */
  $$('.turn').forEach(t => {
    const box = $('.box', t); let ry = -24, rx = -6, v = 0, drag = null, idle = 0;
    const set = () => box.style.transform = `rotateX(${rx}deg) rotateY(${ry}deg)`;
    t.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, ry, rx }; t.setPointerCapture(e.pointerId); });
    t.addEventListener('pointermove', e => { if (!drag) return; const n = drag.ry + (e.clientX - drag.x) * .5; v = n - ry; ry = n; rx = Math.max(-25, Math.min(25, drag.rx - (e.clientY - drag.y) * .2)); set(); idle = 0; });
    const up = () => drag = null; t.addEventListener('pointerup', up); t.addEventListener('pointercancel', up);
    t.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') { ry -= 15; set(); } if (e.key === 'ArrowRight') { ry += 15; set(); } });
    (function tick() { if (!drag) { idle++; v *= .94; ry += v; if (!reduce && idle > 90 && Math.abs(v) < .05) ry += .12; set(); } requestAnimationFrame(tick); })();
  });

  /* ── clinic supply planner ── */
  const pl = $('#plInputs');
  if (pl) {
    const pats = $('#plPatients'), patsOut = $('#plPatientsOut'), months = $('#plMonths'), mix = {};
    D.products.forEach(p => mix[p.id] = p.id === 'nad' ? 40 : 15);
    const rows = $('#plMix');
    rows.innerHTML = D.products.map(p => `<div class="pl-row"><label for="pl-${p.id}">${p.name}<small>${p.cat}</small></label>
      <div class="step"><button type="button" data-id="${p.id}" data-d="-5" aria-label="Less ${p.name}">−</button><output id="pl-${p.id}">${mix[p.id]}%</output><button type="button" data-id="${p.id}" data-d="5" aria-label="More ${p.name}">+</button></div></div>`).join('');
    rows.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; mix[b.dataset.id] = Math.max(0, Math.min(100, mix[b.dataset.id] + +b.dataset.d)); calc(); });
    function calc() {
      const n = +pats.value, m = +months.value, tot = Object.values(mix).reduce((a, b) => a + b, 0) || 1;
      patsOut.textContent = n; $('#plMonthsOut').textContent = m + (m === 1 ? ' month' : ' months');
      D.products.forEach(p => $('#pl-' + p.id).textContent = mix[p.id] + '%');
      const per = D.products.map(p => ({ p, c: Math.ceil(n * m * mix[p.id] / tot) }));
      const sum = per.reduce((a, x) => a + x.c, 0);
      $('#plTotal').textContent = sum.toLocaleString(); $('#plStrips').textContent = (sum * 30).toLocaleString();
      $('#plList').innerHTML = per.map(x => `<li><span>${x.p.name}</span><b>${x.c.toLocaleString()} cartons</b></li>`).join('');
      $('#plShare').textContent = `Mix: ${D.products.map(p => Math.round(mix[p.id] / tot * 100) + '% ' + p.short).join(' · ')}`;
    }
    [pats, months].forEach(i => i.addEventListener('input', calc)); calc();
  }

  /* ── forms → /api ── */
  /* 12/21: Resend is gone, so both forms post straight to the Shopify store's own contact handler (no mail service to maintain).
     /api/subscribe -> newsletter signup (form_type=customer, tagged); /api/clinic -> store contact message (form_type=contact).
     The request is sent no-cors, so the response is opaque: we treat a completed request as success. */
  async function post(url, body) {
    /* TEST PAGE: nothing is sent to the store */
    return { ok: false, j: { message: 'Forms are switched off in this preview. Nothing was sent.' } };
  }
  function wire(form, url, extra, done) {
    if (!form) return; const msg = $('.msg', form.parentElement) || $('.msg', form), btn = $('button[type=submit]', form);
    form.addEventListener('submit', async e => {
      e.preventDefault(); if (!form.reportValidity()) return;
      const data = Object.fromEntries(new FormData(form)); btn.disabled = true; const label = btn.textContent; btn.textContent = 'Sending…'; msg.className = 'msg'; msg.textContent = '';
      try {
        const r = await post(url, { ...data, ref: ref(), page: location.pathname, ...extra() });
        if (r.ok) { done ? done() : (msg.className = 'msg ok', msg.textContent = r.j.message || 'Thank you — you are on the list.'); form.reset(); try { localStorage.setItem('st_joined', '1'); } catch (_) {} }
        else { msg.className = 'msg err'; msg.textContent = r.j.message || 'Something went wrong. Please try again.'; }
      } catch (_) { msg.className = 'msg err'; msg.textContent = 'Network error. Please try again.'; }
      btn.disabled = false; btn.textContent = label;
    });
  }
  $$('form[data-api]').forEach(f => wire(f, f.dataset.api, () => ({ source: f.dataset.source || 'site' })));

  /* ── email capture overlay: once per visitor, after 40% scroll or 25s; ?join opens it; [data-join] links open it ── */
  const cap = $('#cap');
  if (cap) {
    const seen = () => { try { return localStorage.getItem('st_cap') || localStorage.getItem('st_joined'); } catch (_) { return 1; } };
    let lastFocus = null;
    const open = () => { lastFocus = document.activeElement; cap.classList.add('open'); cap.setAttribute('aria-hidden', 'false'); setTimeout(() => $('input[type=email]', cap).focus(), 60); try { localStorage.setItem('st_cap', '1'); } catch (_) {} };
    const close = () => { cap.classList.remove('open'); cap.setAttribute('aria-hidden', 'true'); lastFocus && lastFocus.focus && lastFocus.focus(); };
    $$('[data-close]', cap).forEach(b => b.addEventListener('click', close));
    cap.addEventListener('click', e => { if (e.target === cap) close(); });
    addEventListener('keydown', e => { if (e.key === 'Escape' && cap.classList.contains('open')) close();
      if (e.key === 'Tab' && cap.classList.contains('open')) { const f = $$('a,button,input', cap).filter(x => x.offsetParent); const a = f[0], z = f[f.length - 1]; if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); } } });
    $$('[data-join]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); open(); }));
    wire($('form', cap), '/api/subscribe', () => ({ source: 'overlay' }), () => cap.classList.add('sent'));
    if (/[?&]join\b/.test(location.search)) open();
    else if (!seen() && !navigator.webdriver) {
      let armed = true; const fire = () => { if (armed) { armed = false; open(); } };
      setTimeout(fire, 25000);
      addEventListener('scroll', () => { if (scrollY / (document.body.scrollHeight - innerHeight) > .4) fire(); }, { passive: true });
    }
  }
})();

/* ── 12/6 v2: hero stage grows to full width as you scroll; 3D carton tiles; product rail ── */
(function () {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, fine = matchMedia('(hover:hover) and (pointer:fine)').matches;
  const banner = document.querySelector('.hero-x .banner');
  if (banner && !reduce) {
    let t = 0; const f = () => { t = 0; const r = banner.getBoundingClientRect(); const p = Math.min(1, Math.max(0, 1 - (r.top - innerHeight * .12) / (innerHeight * .55))); banner.style.setProperty('--p', p.toFixed(3)); };
    addEventListener('scroll', () => { if (!t) t = requestAnimationFrame(f); }, { passive: true }); addEventListener('resize', f); f();
  }
  const tiles = $$('.tile3d');
  if (!reduce) {
    tiles.forEach(t => t.classList.add('pre'));
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { const t = e.target, i = tiles.indexOf(t) % 5; setTimeout(() => t.classList.remove('pre'), i * 110); io.unobserve(t); } }), { threshold: .2 });
    tiles.forEach(t => io.observe(t));
  }
  if (fine && !reduce) tiles.forEach(t => {
    const o = t.querySelector('.obj'); if (!o) return;
    t.addEventListener('pointermove', e => { const r = t.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      t.classList.add('tilting'); o.style.setProperty('--ry', (x * 36).toFixed(2) + 'deg'); o.style.setProperty('--rx', (-y * 18).toFixed(2) + 'deg'); o.style.setProperty('--sx', (20 + x * 120).toFixed(1) + '%'); });
    t.addEventListener('pointerleave', () => { t.classList.remove('tilting'); o.style.setProperty('--ry', '0deg'); o.style.setProperty('--rx', '0deg'); o.style.setProperty('--sx', '-40%'); });
  });
  $$('.rail-wrap').forEach(w => {
    const r = w.querySelector('.rail'), prev = w.querySelector('.prev'), next = w.querySelector('.next');
    if (!r || !prev || !next) return; // arrows were removed 12/6 (fitted grid)
    const upd = () => { prev.disabled = r.scrollLeft < 8; next.disabled = r.scrollLeft + r.clientWidth >= r.scrollWidth - 8; w.querySelector('.rail-nav').style.visibility = r.scrollWidth > r.clientWidth + 8 ? '' : 'hidden'; };
    const step = d => { const c = r.querySelector('.tile3d'); r.scrollBy({ left: d * (c ? c.offsetWidth + 20 : 300) * (innerWidth > 900 ? 2 : 1), behavior: reduce ? 'auto' : 'smooth' }); };
    prev.addEventListener('click', () => step(-1)); next.addEventListener('click', () => step(1));
    r.addEventListener('scroll', upd, { passive: true }); addEventListener('resize', upd); upd();
  });
  /* ── 12/7 colour flow: the page tone follows the chapter in the middle of the screen ── */
  const toned = $$('[data-tone]');
  if (toned.length) {
    const root = document.documentElement; let cur = '';
    const pick = () => { const mid = innerHeight * .5; let t = toned[0].dataset.tone;
      for (const el of toned) { const r = el.getBoundingClientRect(); if (r.top <= mid) t = el.dataset.tone; }
      if (t !== cur) { cur = t; root.style.setProperty('--tone', t); } };
    addEventListener('scroll', () => requestAnimationFrame(pick), { passive: true }); pick();
  }

  /* ── 12/7 floating collection bar: after the hero, hidden over the join band and footer ── */
  const cbar = $('.cbar');
  if (cbar) {
    const hero = $('.hero'), stops = $$('#join, .foot, #collection');
    const f = () => { const past = !hero || hero.getBoundingClientRect().bottom < 0;
      const over = stops.some(el => { const r = el.getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0; });
      cbar.classList.toggle('show', past && !over); };
    addEventListener('scroll', f, { passive: true }); f();
  }
})();

/* ── 12/7 shop: bag kept in localStorage; checkout hands the whole bag to STRIP's Shopify store
   via a cart permalink (/cart/<variant>:<qty>,…), which opens Shopify checkout with those lines. ── */
(function () {
  const D = window.STRIP || {}, $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const bag = $('#bag'); if (!bag || !D.shop) return;
  const P = Object.fromEntries((D.products || []).filter(p => p.shop).map(p => [p.id, p]));
  const money = n => '$' + (Number.isInteger(n) ? n : n.toFixed(2));
  let items = {}; try { items = JSON.parse(localStorage.getItem('st_bag') || '{}'); } catch (_) {}
  for (const k of Object.keys(items)) if (!P[k] || !(items[k] > 0)) delete items[k];
  const save = () => { try { localStorage.setItem('st_bag', JSON.stringify(items)); } catch (_) {} };
  const count = () => Object.values(items).reduce((a, b) => a + b, 0);
  const lines = $('.bag-lines', bag), total = $('.bag-total', bag), go = $('.bag-go', bag);
  let lastFocus = null;

  function render() {
    const n = count();
    $$('.bag-n').forEach(el => { el.textContent = n; el.hidden = !n; });
    const keys = Object.keys(items);
    lines.innerHTML = keys.length ? keys.map(id => { const p = P[id], q = items[id];
      return `<div class="bag-line"><img src="${p.img ? `${ROOT}img/${p.img}-480.webp` : `${ROOT}img/box-${id}-120.webp`}" width="120" height="167" alt=""><div><b>${p.name}</b><small>${p.per} per ${p.form === "tablet" ? "tablet" : "strip"} · ${p.count || 30} ${p.form === "tablet" ? "tablets" : "strips"}</small>
        <div class="qty"><button type="button" data-q="${id}" data-d="-1" aria-label="One fewer ${p.name}">−</button><output>${q}</output><button type="button" data-q="${id}" data-d="1" aria-label="One more ${p.name}">+</button></div></div>
        <span class="amt">${money(p.shop.price * q)}</span></div>`; }).join('')
      : `<div class="bag-empty"><p>Your bag is empty.</p><a class="btn btn-line" href="${ROOT}#collection" data-bag-close>Shop the collection</a></div>`;
    const sum = keys.reduce((a, id) => a + P[id].shop.price * items[id], 0);
    total.textContent = money(sum);
    go.removeAttribute('href'); go.setAttribute('role', 'link'); /* TEST PAGE: checkout off */
    go.setAttribute('aria-disabled', 'true');
  }
  function open() { lastFocus = document.activeElement; bag.classList.add('open'); bag.setAttribute('aria-hidden', 'false'); document.body.classList.add('bag-lock'); setTimeout(() => $('.cap-x', bag).focus(), 50); }
  function close() { bag.classList.remove('open'); bag.setAttribute('aria-hidden', 'true'); document.body.classList.remove('bag-lock'); lastFocus && lastFocus.focus && lastFocus.focus(); }

  document.addEventListener('click', e => {
    const add = e.target.closest('[data-add]');
    if (add) { e.preventDefault(); const id = add.dataset.add; if (!P[id]) return; items[id] = (items[id] || 0) + 1; save(); render();
      add.classList.add('added'); const t = add.firstChild; const was = t.textContent; t.textContent = 'Added'; setTimeout(() => { t.textContent = was; add.classList.remove('added'); }, 1400);
      open(); return; }
    if (e.target.closest('[data-bag]')) { e.preventDefault(); open(); return; }
    if (e.target.closest('[data-bag-close]')) { close(); return; }
    const q = e.target.closest('[data-q]');
    if (q) { const id = q.dataset.q; items[id] = (items[id] || 0) + +q.dataset.d; if (items[id] <= 0) delete items[id]; save(); render(); }
  });
  addEventListener('keydown', e => { if (e.key === 'Escape' && bag.classList.contains('open')) close(); });
  addEventListener('storage', e => { if (e.key === 'st_bag') { try { items = JSON.parse(e.newValue || '{}'); } catch (_) { items = {}; } render(); } });
  render();
})();
