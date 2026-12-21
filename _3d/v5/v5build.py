#!/usr/bin/env python3
"""Apply design v5 "Flow" to the site. Run from the repo root:  python3 _3d/v5/v5build.py

* index.html is generated from _3d/v5/home.html (+ _3d/v4/home-schema.json).
* Pages on design v4 (made by _3d/v4/v4build.py) switch to the v5 fonts, stylesheet,
  script and 3D layer. Their content, header/footer markup and scripts stay as they are.
* Booking, Meta landing pages and partner pages are left in their own design.
Idempotent: pages already on v5 are skipped (marker: assets/v5/v5.css).
Font names stay unquoted: some pages copy them into inline JavaScript strings.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'v4'))
import partials
from partials import header, footer

V4_FONTS = partials.FONTS
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;700&amp;family=Inter:wght@400;500;600&amp;display=swap" rel="stylesheet">')
ASSETS = ('<link rel="stylesheet" href="{P}assets/v5/v5.css">\n'
          '<script src="{P}assets/v5/v5.js" data-base="{P}" defer></script>')

ROOT = os.path.abspath('.')
SKIP = {'.git', '_build', '_3d', 'node_modules', 'designs', 'peptides'}

def prefix(path):
    depth = os.path.relpath(path, ROOT).count(os.sep)
    return '../' * depth if depth else './'

tpl = open(os.path.join(HERE, 'home.html'), encoding='utf-8').read()
schema = open(os.path.join(HERE, '..', 'v4', 'home-schema.json'), encoding='utf-8').read()
home = (tpl.replace('{{FONTS}}', FONTS).replace('{{ASSETS}}', ASSETS.format(P='./'))
           .replace('{{HEADER}}', header('./')).replace('{{FOOTER}}', footer('./')).replace('{{SCHEMA}}', schema))
open('index.html', 'w', encoding='utf-8').write(home)

SWAPS = [('Cormorant Garamond, Georgia, serif', 'Inter Tight, system-ui, sans-serif'), ('Cormorant Garamond,Georgia,serif', 'Inter Tight,system-ui,sans-serif'),
         ('Manrope, system-ui, sans-serif', 'Inter, system-ui, sans-serif'), ('Manrope,system-ui,sans-serif', 'Inter,system-ui,sans-serif'),
         ('<meta name="theme-color" content="#07070A">', '<meta name="theme-color" content="#050507">')]
V4_ASSETS = re.compile(r'<link rel="stylesheet" href="[./]*assets/v4/v4\.css">\s*<script src="[./]*assets/v4/v4\.js"[^>]*></script>')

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
        if 'assets/v4/v4.css' not in s or 'assets/v5/v5.css' in s:
            continue
        P = prefix(path)
        s = s.replace(V4_FONTS, FONTS, 1)
        s, k = V4_ASSETS.subn(ASSETS.format(P=P), s, count=1)
        if not k:
            print('no v4 assets block in', path); continue
        for a, b in SWAPS:
            s = s.replace(a, b)
        s = s.replace('class="v4 v4-inner"', 'class="v4 v5 v4-inner"', 1)
        open(path, 'w', encoding='utf-8').write(s)
        n += 1
print('home rebuilt; inner pages updated:', n)
