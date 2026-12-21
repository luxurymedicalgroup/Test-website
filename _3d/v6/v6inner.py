#!/usr/bin/env python3
"""Restyle every inner page to match homepage v6 (Chandler's design). Run from the repo root:
    python3 _3d/v6/v6inner.py
Pages on design v5 keep their content and scripts. They get the v6 fonts (Cinzel, Jost,
JetBrains Mono), the v6 menu bar and footer, assets/v6/v6.css (loaded after v5.css, which
still maps the old inline styles) and assets/v6/v6.js (menu, progress bar, reveals and the
gold particle sphere + grid floor, no WebGL). Booking, Meta landing and partner pages are
left as they are. Idempotent (marker: assets/v6/v6.css). Font names stay unquoted.
"""
import os, re
ROOT = os.path.abspath('.')
SKIP = {'.git', '_build', '_3d', 'node_modules', 'designs', 'peptides'}
FONTS_OLD = re.compile(r'<link href="https://fonts.googleapis.com/css2\?family=Inter\+Tight[^"]*" rel="stylesheet">')
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600&amp;family=Jost:wght@200;300;400;500;600&amp;family=JetBrains+Mono:wght@400;500&amp;display=swap" rel="stylesheet">'
HEADER_RE = re.compile(r'<a class="skip" href="#main">Skip to content</a>.*?<div class="drawer" id="drawer".*?</div>', re.S)
FOOTER_RE = re.compile(r'<footer class="ft">.*?</footer>', re.S)

NAV = [('medical-weight-loss/', 'Weight loss'), ('injury-recovery/', 'Recovery'), ('memberships-pricing/', 'Memberships'),
       ('peptide-library/', 'Peptides'), ('first-responders/', 'First responders'), ('about/', 'About'), ('partners/', 'Partner with us')]
MORE = [('performance/', 'Performance'), ('hormone-support/', 'Hormone support'), ('learn/', 'Learning center'),
        ('locations/', 'Locations'), ('eligibility-quiz/', 'Find your program'), ('faq/', 'FAQ')]

def header(P, cur):
    a = lambda h, t: '<a href="%s%s"%s>%s</a>' % (P, h, ' aria-current="page"' if cur and h.startswith(cur) else '', t)
    links = ''.join(a(h, t) for h, t in NAV) + ''.join(a(h, t).replace('<a ', '<a class="v6-more" ', 1) for h, t in MORE)
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="v6-prog" aria-hidden="true"></div>
<header class="v6-hd" id="v6hdr">
<nav class="v6-nav" aria-label="Main menu">
<a class="v6-brand" href="{P}"><img src="{P}assets/lmg-mark.png" alt="" width="34" height="34">LUXURY MEDICAL GROUP</a>
<div class="v6-links" id="v6links">{links}</div>
<div class="v6-act"><a class="v6-btn v6-gold" href="{P}booking.html">Free consultation</a><button class="v6-menu" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="v6links">≡</button></div>
</nav>
</header>'''

def footer(P):
    cols = [('Programs', [('eligibility-quiz/', 'Find your program'), ('medical-weight-loss/', 'Weight loss'), ('peptide-library/', 'Peptide therapy'),
                          ('hormone-support/', 'Hormone support'), ('injury-recovery/', 'Injury recovery'), ('performance/', 'Performance'),
                          ('memberships-pricing/', 'Memberships and pricing'), ('membership-experience/', 'A day in your membership'),
                          ('patient-tools/dosing-calculator/', 'Dosing calculator')]),
            ('Locations', [('locations/denver/', 'Denver'), ('locations/colorado-springs/', 'Colorado Springs'), ('locations/fort-collins/', 'Fort Collins'),
                           ('locations/aspen/', 'Aspen'), ('locations/vail/', 'Vail'), ('locations/castle-rock/', 'Castle Rock'),
                           ('locations/lone-tree/', 'Lone Tree'), ('locations/parker/', 'Parker'), ('locations/', 'All 50 states')]),
            ('Company', [('about/', 'About and our physician'), ('first-responders/', 'First responder program'), ('partners/', 'Partner with us'),
                         ('learn/', 'Learning center'), ('glp-1-strength-guide/', 'Free GLP-1 strength guide'), ('faq/', 'FAQ'),
                         ('safety-and-eligibility/', 'Safety and eligibility'), ('editorial-policy/', 'Editorial policy'), ('privacy-policy/', 'Privacy policy')])]
    c = ''.join('<div><h4>%s</h4>%s</div>' % (t, ''.join(f'<a href="{P}{h}">{x}</a>' for h, x in xs)) for t, xs in cols)
    return f'''<footer class="v6-ft">
<div class="v6-wrap">
<div class="v6-fgrid">
<div><a class="v6-brand" href="{P}" style="margin-bottom:16px"><img src="{P}assets/lmg-mark.png" alt="" width="34" height="34">LUXURY MEDICAL GROUP</a><p>Team-guided concierge wellness. Based in Denver, Colorado. Serving patients by telehealth nationwide, and internationally where legally permitted.</p><p style="margin-top:12px"><a href="tel:+17206158162">(720) 615-8162</a><a href="mailto:lmg@luxurymedicalgroup.com" style="color:var(--gold)">lmg@luxurymedicalgroup.com</a><a href="https://share.google/5YFbiOOjetCxjzvZS" rel="noopener">Google reviews</a></p></div>
{c}
</div>
<div class="v6-legal"><span>© 2026 Luxury Medical Group LLC. Treatment requires medical evaluation and provider approval. Results vary. Not for emergencies: call 911.</span><span>We do not bill insurance.</span></div>
</div>
</footer>'''

def prefix(path):
    depth = os.path.relpath(path, ROOT).count(os.sep)
    return '../' * depth if depth else './'

n = 0
for d, dirs, files in os.walk(ROOT):
    dirs[:] = [x for x in dirs if x not in SKIP]
    for fn in files:
        if not fn.endswith('.html'):
            continue
        path = os.path.join(d, fn)
        if os.path.abspath(path) == os.path.join(ROOT, 'index.html'):
            continue
        s = open(path, encoding='utf-8').read()
        if 'assets/v5/v5.css' not in s or 'assets/v6/v6.css' in s:
            continue
        P = prefix(path)
        cur = os.path.relpath(path, ROOT).split(os.sep)[0].replace('.html', '') + '/'
        s = FONTS_OLD.sub(FONTS, s, count=1)
        s = re.sub(r'(<link rel="stylesheet" href="[./]*assets/v5/v5\.css">)\s*<script src="[./]*assets/v5/v5\.js"[^>]*></script>',
                   lambda m: m.group(1) + f'\n<link rel="stylesheet" href="{P}assets/v6/v6.css">\n<script src="{P}assets/v6/v6.js" data-base="{P}" defer></script>', s, count=1)
        s, k1 = HEADER_RE.subn(lambda m: header(P, cur), s, count=1)
        s, k2 = FOOTER_RE.subn(lambda m: footer(P), s, count=1)
        if not (k1 and 'assets/v6/v6.js' in s):
            print('skipped (structure):', path); continue
        for a, b in [('Inter Tight, system-ui, sans-serif', 'Jost, system-ui, sans-serif'), ('Inter Tight,system-ui,sans-serif', 'Jost,system-ui,sans-serif'),
                     ('Inter, system-ui, sans-serif', 'Jost, system-ui, sans-serif'), ('Inter,system-ui,sans-serif', 'Jost,system-ui,sans-serif'),
                     ('font-family:Inter Tight,sans-serif', 'font-family:Jost,sans-serif'), ('<meta name="theme-color" content="#050507">', '<meta name="theme-color" content="#050506">')]:
            s = s.replace(a, b)
        s = s.replace('class="v4 v5 v4-inner"', 'class="v4 v5 v6 v4-inner"', 1)
        open(path, 'w', encoding='utf-8').write(s)
        n += 1
print('inner pages updated:', n)
