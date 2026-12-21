#!/usr/bin/env python3
"""Copy the v6 design from this test site onto a checkout of the live site (LuxuryMedicalGroup V3).
Run from the Test-website root:  python3 _3d/v6/golive.py /path/to/live-checkout

* Home page: built fresh with v6build.py --production (index, follow; no preview banner).
* Pages restyled on the test site (they load assets/v6/v6.css) replace their live copies, with
  the test-only changes undone: the live page's own robots tag is put back and the preview
  banner is removed. Links stay relative, which works on the live domain.
* Every other live page (booking, Meta landing pages, partner pages, old .html pages, robots.txt,
  CNAME, assets/js/lmg-meta.js) is left exactly as it is.
* Only the stylesheets and scripts the new pages need are copied: assets/v5/v5.css, assets/v6/.
"""
import os, re, sys, shutil, subprocess
LIVE = os.path.abspath(sys.argv[1]); TEST = os.path.abspath('.')
SKIP = {'.git', '_build', '_3d', 'node_modules', 'designs', 'peptides'}
ROBOTS = re.compile(r'<meta name="robots" content="[^"]*">\n?')
BANNER = re.compile(r'<div class="preview-bar" data-preview[^>]*>.*?</div>\n?', re.S)

subprocess.run([sys.executable, '_3d/v6/v6build.py', '--production', '--out=' + os.path.join(LIVE, 'index.html')], check=True)
done, missing = 0, []
for d, dirs, files in os.walk(TEST):
    dirs[:] = [x for x in dirs if x not in SKIP]
    for fn in files:
        if not fn.endswith('.html'): continue
        tp = os.path.join(d, fn); rel = os.path.relpath(tp, TEST)
        if rel == 'index.html': continue
        s = open(tp, encoding='utf-8').read()
        if 'assets/v6/v6.css' not in s: continue
        lp = os.path.join(LIVE, rel)
        if not os.path.exists(lp): missing.append(rel); continue
        live = open(lp, encoding='utf-8').read()
        m = ROBOTS.search(live)
        s = ROBOTS.sub(lambda _: m.group(0) if m else '', s, count=1)
        s = BANNER.sub('', s, count=1)
        open(lp, 'w', encoding='utf-8').write(s); done += 1
os.makedirs(os.path.join(LIVE, 'assets/v5'), exist_ok=True)
shutil.copy2('assets/v5/v5.css', os.path.join(LIVE, 'assets/v5/v5.css'))
shutil.copytree('assets/v6', os.path.join(LIVE, 'assets/v6'), dirs_exist_ok=True)
print('restyled pages copied:', done, '| not on live (skipped):', missing)
