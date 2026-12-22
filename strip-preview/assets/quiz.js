/* Find your strip: three questions, one suggestion. Answers stay on the page; nothing is stored or sent. */
(() => {
  const box = document.querySelector('#quizBox'); if (!box) return;
  const D = window.STRIP, ROOT = document.documentElement.dataset.root || '', P = Object.fromEntries(D.products.map(p => [p.id, p]));
  const Q = [
    ['What are you shopping for?', [['focus', 'Focus'], ['calm', 'Calm'], ['energy', 'Energy'], ['recovery', 'Recovery'], ['performance', 'Performance'], ['metabolic', 'Metabolic']]],
    ['Which format do you prefer?', [['strip', 'A strip that melts'], ['tablet', 'A small tablet'], ['any', 'Either is fine']]],
    ['Does any of this apply to you?', [['none', 'None of these'], ['care', 'Pregnant, nursing, taking medication or managing a condition'], ['minor', 'I am under 18']]]
  ];
  const PICK = { focus: ['selank-semax'], calm: ['selank-semax'], energy: ['nad', 'nad-tablets'], recovery: ['wolverine', 'bpc-157-tablets'], performance: ['cjc-ipa'], metabolic: ['focused-health'] };
  const a = []; let started = false;
  const paint = html => { box.innerHTML = `<div class="prog" aria-hidden="true">${Q.map((_, i) => `<i class="${i < a.length || i === a.length ? 'on' : ''}"></i>`).join('')}</div>${html}${a.length ? '<button class="back" type="button">Back</button>' : ''}`; if (started) { const h = box.querySelector('h3'); h.tabIndex = -1; h.focus({ preventScroll: true }); } };
  function show() {
    if (a.length < Q.length) { const [q, o] = Q[a.length]; return paint(`<h3>${q}</h3><div class="opts">${o.map(([v, t]) => `<button type="button" data-v="${v}">${t}</button>`).join('')}</div>`); }
    if (a[2] === 'minor') return paint('<h3>STRIP is for adults.</h3><p>These products are not for anyone under 18.</p>');
    const list = PICK[a[0]], tab = list[1], p = P[a[1] === 'tablet' && tab ? tab : list[0]], only = a[1] === 'tablet' && !tab ? ' This one comes as a strip.' : '';
    const stack = D.stacks.find(s => s.items.includes(p.id)), care = a[2] === 'care';
    paint(`<div class="qres"><img src="${ROOT}img/${p.img}-480.webp" alt=""><div><span class="eyebrow">${p.code}</span><h3>${p.name}</h3><p>${p.per} per ${p.form}, ${p.count} per pack.${only}</p></div></div>
      ${care ? `<p><b>Talk with your healthcare provider before ordering.</b> Bring the full compound list with you.</p><p style="margin-top:16px"><a class="btn btn-line" href="${ROOT}products/${p.id}/">See what is inside</a></p>` : `<div class="slot"></div>${stack ? `<p class="small">Also in the <a class="link" href="${ROOT}#stacks">${stack.name} stack</a>.</p>` : ''}`}`);
    if (!care) window.STRIPshop.chooser(box.querySelector('.slot'), p.id);
  }
  box.addEventListener('click', e => { const b = e.target.closest('[data-v]'); if (b) { started = true; a.push(b.dataset.v); show(); } else if (e.target.closest('.back')) { a.pop(); show(); } });
  show();
})();
