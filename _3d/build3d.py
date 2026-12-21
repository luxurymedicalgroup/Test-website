#!/usr/bin/env python3
"""Turn a copy of the live site (LuxuryMedicalGroup V3) into the 3D preview.

Run from the repo root after copying the live files in:  python3 _3d/build3d.py
Idempotent. It:
  * keeps every page noindex (preview only) and writes a block-all robots.txt
  * rewrites root-absolute links (/booking.html) to relative ones so the site works
    from a sub-folder such as https://<user>.github.io/Test-website/
  * adds the 3D layer (assets/3d/lmg-3d.css + lmg-3d.js) to every page that uses the
    main site design (assets/site.css). Ad landing pages, booking and partner pages keep
    their own design untouched apart from the two steps above.
"""
import os, re, sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
SKIP_DIRS = {'.git', '_build', '_3d', 'node_modules'}
TOP = sorted((n for n in os.listdir(ROOT) if not n.startswith('.')), key=len, reverse=True)
top_alt = '|'.join(re.escape(n) for n in TOP)
# "/name..." inside an attribute or a JS string, never "//host" or a full URL
ABS = re.compile(r'(?P<q>["\'(])/(?P<p>(?:' + top_alt + r')(?=[/"\'?#)])|(?=["\'?#]))')
ROBOTS = re.compile(r'<meta\s+name="robots"[^>]*>', re.I)
MARK = '<!-- lmg-3d -->'
BANNER = '<div class="preview-bar" data-preview>3D preview site. Not the live Luxury Medical Group website.</div>'

def rel_prefix(path):
    depth = os.path.relpath(path, ROOT).count(os.sep)
    return '../' * depth if depth else './'

def process(path):
    with open(path, encoding='utf-8') as f:
        html = f.read()
    orig = html
    pre = rel_prefix(path)
    html = ABS.sub(lambda m: m.group('q') + pre + m.group('p'), html)
    if ROBOTS.search(html):
        html = ROBOTS.sub('<meta name="robots" content="noindex, nofollow">', html)
    else:
        html = re.sub(r'(<head[^>]*>)', r'\1\n<meta name="robots" content="noindex, nofollow">', html, count=1)
    if 'data-preview' not in html:
        html = re.sub(r'(<body[^>]*>)', r'\1\n' + BANNER, html, count=1)
    top = os.path.relpath(path, ROOT).split(os.sep)[0]
    if 'assets/site.css' in html and MARK not in html and top not in ('designs', 'peptides'):
        tags = (MARK + '\n<link rel="stylesheet" href="{p}assets/3d/lmg-3d.css">\n'
                '<script src="{p}assets/3d/lmg-3d.js" data-base="{p}" defer></script>\n').format(p=pre)
        html = html.replace('</head>', tags + '</head>', 1)
    if html != orig:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(html)
        return True
    return False

n = 0
for d, dirs, files in os.walk(ROOT):
    dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
    for fn in files:
        if fn.endswith('.html') and process(os.path.join(d, fn)):
            n += 1
with open(os.path.join(ROOT, 'robots.txt'), 'w') as f:
    f.write('# 3D preview site: keep it out of search engines.\nUser-agent: *\nDisallow: /\n')
print('updated', n, 'pages')
