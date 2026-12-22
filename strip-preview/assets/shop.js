/* STRIP shop: plan chooser (subscribe and save / one time), stacks, quick add, bag.
   Prices, savings and stacks come from window.STRIP, set in the page head by build.py.
   PREVIEW: checkout is off. To go live, map each line to its Shopify variant and selling plan. */
(() => {
  const D = window.STRIP, ROOT = document.documentElement.dataset.root || '', $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const bag = $('#bag'); if (!bag || !D) return;
  const P = Object.fromEntries(D.products.map(p => [p.id, p])), S = Object.fromEntries(D.stacks.map(s => [s.id, s]));
  const round = n => Math.round(n * 100) / 100, money = n => '$' + (Number.isInteger(round(n)) ? round(n) : round(n).toFixed(2)), off = n => round(n * (1 - D.save / 100));
  const unit = p => p.form === 'tablet' ? 'tablet' : 'strip';

  /* a bag key is "nad" (one time), "nad~sub" (monthly) or "stack:focus-energy" */
  const line = key => {
    if (key.startsWith('stack:')) { const s = S[key.slice(6)]; return s && { name: s.name + ' stack', img: P[s.items[0]].img, note: s.items.map(i => P[i].name).join(' + ') + ' · one time', price: off(s.items.reduce((a, i) => a + P[i].shop.price, 0)) }; }
    const [id, sub] = key.split('~'), p = P[id]; return p && { name: p.name, img: p.img, note: `${p.count} ${unit(p)}s · ${sub ? 'renews monthly' : 'one time'}`, price: sub ? off(p.shop.price) : p.shop.price };
  };
  let items = {}; try { items = JSON.parse(localStorage.getItem('st_bag2') || '{}'); } catch (_) {}
  for (const k of Object.keys(items)) if (!line(k) || !(items[k] > 0)) delete items[k];
  const lines = $('.bag-lines', bag), total = $('.bag-total', bag), go = $('.bag-go', bag); let lastFocus = null;

  function render() {
    try { localStorage.setItem('st_bag2', JSON.stringify(items)); } catch (_) {}
    const keys = Object.keys(items), n = keys.reduce((a, k) => a + items[k], 0);
    $$('.bag-n').forEach(el => { el.textContent = n; el.hidden = !n; });
    lines.innerHTML = keys.length ? keys.map(k => { const l = line(k); return `<div class="bag-line"><img src="${ROOT}img/${l.img}-480.webp" width="64" height="89" alt=""><div><b>${l.name}</b><small>${l.note}</small>
      <div class="qty"><button type="button" data-q="${k}" data-d="-1" aria-label="One fewer ${l.name}">−</button><output>${items[k]}</output><button type="button" data-q="${k}" data-d="1" aria-label="One more ${l.name}">+</button></div></div><span class="amt">${money(l.price * items[k])}</span></div>`; }).join('')
      : `<div class="bag-empty"><p>Your bag is empty.</p><a class="btn btn-gold" href="${ROOT}#collection" data-bag-close>Shop the collection</a></div>`;
    total.textContent = money(keys.reduce((a, k) => a + line(k).price * items[k], 0));
    go.removeAttribute('href'); go.setAttribute('role', 'link'); go.setAttribute('aria-disabled', 'true');
  }
  const open = () => { lastFocus = document.activeElement; bag.classList.add('open'); bag.setAttribute('aria-hidden', 'false'); document.body.classList.add('bag-lock'); setTimeout(() => $('.cap-x', bag).focus(), 50); };
  const close = () => { bag.classList.remove('open'); bag.setAttribute('aria-hidden', 'true'); document.body.classList.remove('bag-lock'); lastFocus && lastFocus.focus && lastFocus.focus(); };
  const add = key => { items[key] = (items[key] || 0) + 1; render(); if (quick.open) quick.close(); open(); };

  /* plan chooser, used on product pages, in quick add and in the quiz result */
  let uid = 0;
  function chooser(el, id) {
    const p = P[id], name = 'plan' + (++uid), u = unit(p), full = p.shop.price, sub = off(full);
    const row = (v, label, price, on) => `<label class="plan"><input type="radio" name="${name}" value="${v}" ${on ? 'checked' : ''}><span><b>${label}</b><small>${money(round(price / p.count).toFixed(2) * 1)} per ${u}</small></span><span class="p"><b>${money(price)}</b>${v ? `<small><s>${money(full)}</s></small>` : ''}</span></label>`;
    el.classList.add('chooser');
    el.innerHTML = `<fieldset class="plans"><legend>How would you like to buy ${p.name}?</legend>${row('sub', `Subscribe and save ${D.save}%`, sub, true)}${row('', 'One-time purchase', full, false)}</fieldset><button class="btn btn-gold" type="button"></button><p class="terms" aria-live="polite"></p>`;
    const isSub = () => $('input:checked', el).value === 'sub', btn = $('.btn', el);
    const upd = () => { btn.textContent = `Add to bag · ${money(isSub() ? sub : full)}`; $('.terms', el).textContent = isSub() ? `Cancel anytime. Renews every month at ${money(sub)} plus shipping and tax until you cancel.` : 'One pack, no renewal.'; };
    el.addEventListener('change', upd); btn.addEventListener('click', () => add(id + (isSub() ? '~sub' : ''))); upd();
    return () => btn.click();
  }
  window.STRIPshop = { chooser };

  const quick = document.createElement('dialog'); quick.id = 'quick'; quick.setAttribute('aria-labelledby', 'quickH'); document.body.append(quick);
  quick.addEventListener('click', e => { if (e.target === quick || e.target.closest('[data-x]')) quick.close(); });
  const openQuick = id => { const p = P[id]; quick.innerHTML = `<div class="qh"><img src="${ROOT}img/${p.img}-480.webp" alt=""><div><span class="eyebrow">${p.code}</span><h2 id="quickH">${p.name}</h2></div><button class="cap-x" type="button" data-x aria-label="Close">✕</button></div><div></div>`; chooser(quick.lastElementChild, id); quick.showModal(); };

  const page = $('[data-plan]'), addPage = page && chooser(page, page.dataset.plan);
  document.addEventListener('click', e => {
    const t = s => e.target.closest(s); let b;
    if (b = t('[data-quick]')) return openQuick(b.dataset.quick);
    if (b = t('[data-stack]')) return add('stack:' + b.dataset.stack);
    if (t('[data-buybar]')) return addPage();
    if (t('[data-bag]')) { e.preventDefault(); return open(); }
    if (t('[data-bag-close]')) return close();
    if (b = t('[data-q]')) { const k = b.dataset.q; items[k] = (items[k] || 0) + +b.dataset.d; if (items[k] <= 0) delete items[k]; render(); }
  });
  addEventListener('keydown', e => { if (!bag.classList.contains('open')) return; if (e.key === 'Escape') close();
    if (e.key === 'Tab') { const f = $$('a[href],button', bag).filter(x => x.offsetParent), a = f[0], z = f[f.length - 1]; if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); } } });
  render();
})();
