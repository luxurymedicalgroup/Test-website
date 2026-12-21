#!/usr/bin/env python3
"""Homepage design v6: Chandler's own redesign (_3d/v6/original.html, from lmg-homepage-redesign.zip),
adapted for the test site. Run from the repo root: python3 _3d/v6/v6build.py

Only the home page changes; every other page keeps design v5.
Adaptations, nothing else: links to the live domain become relative, photos use the
site's existing copies, noindex/nofollow + preview banner (test site), canonical/OG tags,
the site's Meta Pixel + GA4 script, and the home page's JSON-LD schema.
"""
import os, re, sys
PROD = '--production' in sys.argv  # live site: indexable, no preview banner
OUT = next((a.split('=',1)[1] for a in sys.argv if a.startswith('--out=')), 'index.html')
HERE = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(HERE, 'original.html'), encoding='utf-8').read()
schema = open(os.path.join(HERE, '..', 'v4', 'home-schema.json'), encoding='utf-8').read()
schema = schema.replace('"#what-is-lmg .q", "#what-is-lmg .a"', '"h1", "#statement"')

s = s.replace('https://www.luxurymedicalgroup.com/', '')
for img in ('chandler-phillips', 'dr-hill', 'nicole-reinhardt'):
    s = s.replace(f'src="assets/{img}.jpg"', f'src="assets/img/{img}.jpg"')
s = s.replace('class="brand" href="#"', 'class="brand" href="./"')
s = s.replace('<meta name="robots" content="noindex">', '\n'.join([
    ('<meta name="robots" content="index, follow">' if PROD else '<meta name="robots" content="noindex, nofollow">'),
    '<link rel="canonical" href="https://www.luxurymedicalgroup.com/">',
    '<meta property="og:type" content="website">',
    '<meta property="og:site_name" content="Luxury Medical Group">',
    '<meta property="og:title" content="Concierge Weight Management &amp; Longevity Care | Luxury Medical Group">',
    '<meta property="og:url" content="https://www.luxurymedicalgroup.com/">',
    '<meta property="og:image" content="https://www.luxurymedicalgroup.com/assets/lmg-logo-full.png">',
    '<meta name="twitter:card" content="summary_large_image">',
    '<meta name="theme-color" content="#050506">',
    '<link rel="icon" href="assets/lmg-mark.png">',
    '<script src="assets/js/lmg-meta.js" defer></script>',
    '<script type="application/ld+json">' + schema.strip() + '</script>']), 1)
if not PROD:
    s = s.replace('</head>', '<style>header{inset:42px 0 auto!important}</style>\n</head>', 1)
    s = s.replace('<body>', '<body>\n<div class="preview-bar" data-preview style="position:relative;z-index:60;background:#C9A45C;color:#140F04;font:500 12.5px Jost,system-ui,sans-serif;text-align:center;padding:7px 14px">3D preview site. Not the live Luxury Medical Group website.</div>', 1)
assert 'luxurymedicalgroup.com/' not in re.sub(r'<script type="application/ld\+json">.*?</script>|<link rel="canonical"[^>]*>|<meta property="og:[^>]*>', '', s, flags=re.S)
open(OUT, 'w', encoding='utf-8').write(s)
print(OUT, 'built from v6 original', '(production)' if PROD else '(test site)')
