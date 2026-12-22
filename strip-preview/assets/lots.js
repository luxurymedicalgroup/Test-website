/* Lot lookup. Add each posted certificate here, for example: "A1234": "coa/A1234.pdf" */
const LOTS = {};
(() => { const f = document.querySelector('#lotForm'); if (!f) return; const m = f.querySelector('.msg');
  f.addEventListener('submit', e => { e.preventDefault(); const v = f.lot.value.trim().toUpperCase(); m.textContent = ''; if (!v) { m.textContent = 'Enter a lot number.'; return; }
    if (Object.hasOwn(LOTS, v)) { const a = document.createElement('a'); a.className = 'link'; a.href = LOTS[v]; a.textContent = 'Open the certificate for lot ' + v; m.append(a); } else m.textContent = 'No certificate is posted for lot ' + v + ' yet.'; }); })();
