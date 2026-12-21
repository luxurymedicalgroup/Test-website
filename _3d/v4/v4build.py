#!/usr/bin/env python3
"""Apply design v4 to the site. Run from the repo root:  python3 _3d/v4/v4build.py

* index.html is generated from _3d/v4/home.html (new home page, written from scratch).
* Every other page in the main site design (uses assets/site.css) keeps its content and
  scripts, and gets the new header, footer, fonts, palette and the v4 3D layer.
* Booking, Meta landing pages and partner pages are left in their own design.
Idempotent: pages already on v4 are skipped (marker: assets/v4/v4.css).
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from partials import FONTS, ASSETS, header, footer

ROOT = os.path.abspath('.')
SKIP = {'.git', '_build', '_3d', 'node_modules', 'designs', 'peptides'}

def prefix(path):
    depth = os.path.relpath(path, ROOT).count(os.sep)
    return '../' * depth if depth else './'

# ---- home ----
tpl = open('_3d/v4/home.html', encoding='utf-8').read()
schema = open('_3d/v4/home-schema.json', encoding='utf-8').read()
home = (tpl.replace('{{FONTS}}', FONTS).replace('{{ASSETS}}', ASSETS.format(P='./'))
           .replace('{{HEADER}}', header('./')).replace('{{FOOTER}}', footer('./')).replace('{{SCHEMA}}', schema))
open('index.html', 'w', encoding='utf-8').write(home)

# ---- palette + type for the inline styles of existing pages ----
SWAPS = [
    ("Cinzel, Georgia, serif", 'Cormorant Garamond, Georgia, serif'), ('Cinzel,Georgia,serif', 'Cormorant Garamond,Georgia,serif'),
    ('Jost, system-ui, sans-serif', 'Manrope, system-ui, sans-serif'), ('Jost,system-ui,sans-serif', 'Manrope,system-ui,sans-serif'),
    ('#0B0B0C', '#07070A'), ('#0b0b0c', '#07070A'), ('#121211', '#0E0E12'), ('#0E0E0D', '#0B0B0F'), ('#1A1916', '#121217'),
    ('#C9A45C', '#D6B06A'), ('#F3DFA6', '#F6E3B4'), ('#8B6B2F', '#8E6A2C'), ('#E2C68A', '#EBCB8B'),
    ('#2A2722', 'rgba(232,214,170,0.14)'), ('#3A362F', 'rgba(232,214,170,0.28)'),
    ('#F5F3EE', '#F4EFE6'), ('#A8A49C', '#9C978E'), ('#D9D5CC', '#D8D3C9'),
]
HEADER_RE = re.compile(r'<header\b.*?</header>', re.S)
FOOTER_RE = re.compile(r'<footer\b.*?</footer>', re.S)
FONT_RE = re.compile(r'<link rel="preconnect" href="https://fonts.googleapis.com">\s*<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\s*<link href="https://fonts.googleapis.com/css2\?family=Cinzel[^"]*" rel="stylesheet">')
OLD3D_RE = re.compile(r'<!-- lmg-3d -->\s*<link[^>]*lmg-3d\.css">\s*<script[^>]*lmg-3d\.js"[^>]*></script>\s*')

def section_of(path):
    return os.path.relpath(path, ROOT).split(os.sep)[0].replace('.html', '')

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
        if 'assets/site.css' not in s or 'assets/v4/v4.css' in s:
            continue
        P = prefix(path)
        s = OLD3D_RE.sub('', s)
        s = FONT_RE.sub(FONTS, s, count=1)
        s = s.replace('<link rel="stylesheet" href="%sassets/site.css">' % ('' if P == './' else P), '<link rel="stylesheet" href="%sassets/site.css">\n%s' % ('' if P == './' else P, ASSETS.format(P=P)), 1)
        if 'assets/v4/v4.css' not in s:  # site.css linked with another spelling
            s = s.replace('</head>', ASSETS.format(P=P) + '\n</head>', 1)
        s = s.replace('<meta name="theme-color" content="#0B0B0C">', '<meta name="theme-color" content="#07070A">')
        cur = section_of(path) + '/'
        main = '<main' not in s
        s = HEADER_RE.sub(lambda m: header(P, cur) + ('\n<main id="main">' if main else ''), s, count=1)
        s = FOOTER_RE.sub(lambda m: ('</main>\n' if main else '') + footer(P), s, count=1)
        for a, b in SWAPS:
            s = s.replace(a, b)
        s = re.sub(r'<body([^>]*)>', lambda m: '<body%s>' % (m.group(1) + ' class="v4 v4-inner"' if 'class=' not in m.group(1) else m.group(1)), s, count=1)
        open(path, 'w', encoding='utf-8').write(s)
        n += 1
print('home rebuilt; inner pages updated:', n)
