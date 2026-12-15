#!/usr/bin/env python3
"""Generate the peptide library: an index artboard for the design canvas and one page per peptide.

Usage: python3 make_library.py PROJECT_DIR PEPTIDE_DIR"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from peptides import P, CATEGORIES, STATUS_LABEL  # noqa: E402

PROJECT, PEP_DIR = sys.argv[1], sys.argv[2]
os.makedirs(PEP_DIR, exist_ok=True)

for p in P:
    if p["slug"] == "klow":
        p["legal"] = ("None of the components is FDA approved for these uses. BPC-157, TB-500, KPV and GHK-Cu have been on FDA's restricted "
                      "compounding list, and their status has been under review in 2026.")

SOURCES = {
    "semaglutide": [("SURMOUNT-5: tirzepatide vs semaglutide (ACC)", "https://www.acc.org/latest-in-cardiology/journal-scans/2025/07/10/09/09/SURMOUNT-5")],
    "tirzepatide": [("SURMOUNT-5: tirzepatide vs semaglutide (ACC)", "https://www.acc.org/latest-in-cardiology/journal-scans/2025/07/10/09/09/SURMOUNT-5")],
    "retatrutide": [("Eli Lilly: TRIUMPH-1 results", "https://investor.lilly.com/news-releases/news-release-details/lillys-triple-agonist-retatrutide-delivered-powerful-weight-loss")],
    "cagrilintide": [("ACC: REDEFINE 1 and 2", "https://www.acc.org/latest-in-cardiology/journal-scans/2025/07/02/14/43/redefine-1-and-redefine-2"),
                     ("PharmExec: CagriSema NDA submitted", "https://www.pharmexec.com/view/novo-nordisk-submits-nda-fda-cagrisema")],
    "mazdutide": [("Mazdutide: First Approval (Drugs, 2025)", "https://pubmed.ncbi.nlm.nih.gov/41028652/")],
    "survodutide": [("AJMC: SYNCHRONIZE-2 results", "https://www.ajmc.com/view/dual-agonist-survodutide-delivers-up-to-13-1-weight-loss-in-t2d")],
    "bpc-157": [("BPC-157 systematic review (PMC)", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12313605/"),
                ("BPC-157 for musculoskeletal healing (PMC)", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12446177/")],
    "tb-500": [("Thymosin beta-4: a regenerative peptide (PubMed)", "https://pubmed.ncbi.nlm.nih.gov/22074294/"),
               ("Thymosin beta-4 in dermal healing (PubMed)", "https://pubmed.ncbi.nlm.nih.gov/23050815/")],
    "ghk-cu": [("GHK peptide in skin regeneration (PMC)", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4508379/")],
    "ss-31": [("FDA: accelerated approval for Barth syndrome", "https://www.fda.gov/news-events/press-announcements/fda-grants-accelerated-approval-first-treatment-barth-syndrome")],
}
GENERAL_SOURCE = ("AJMC: what to know about FDA's 2026 peptide reversal", "https://ajmc.com/view/5-things-to-know-about-the-fda-s-peptide-reversal")

BADGE_COLORS = {"approved": "#7FB58A", "abroad": "#8FB3D9", "investigational": "#E2C68A", "research": "#C9A0A0", "blend": "#B9A6D9"}


def badge(status):
    c = BADGE_COLORS[status]
    return ('<span style="align-self: flex-start; display: inline-flex; align-items: center; gap: 8px; border: 1px solid %s; color: %s; '
            'font-size: 12px; font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase; padding: 6px 12px">'
            '<span aria-hidden="true" style="width: 7px; height: 7px; border-radius: 50%%; background: %s"></span>%s</span>' % (c, c, c, STATUS_LABEL[status]))


HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>%s</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
body{margin:0;background:#0B0B0C}
a{color:#C9A45C}a:hover{color:#E2C68A}
details summary{cursor:pointer;list-style:none}
</style>
</helmet>
<div style="background: #0B0B0C; color: #F5F3EE; font-family: Inter, sans-serif; line-height: 1.7">
<dc-import name="Header" hint-size="100%%,88px"></dc-import>
"""
TAIL = """
<dc-import name="Footer" hint-size="100%%,440px"></dc-import>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1440,"height":%d}}'>
class Component extends DCLogic {
renderVals() { return {}; }
}
</script>
</body>
</html>
"""
H2 = '<h2 id="%s" style="margin: 18px 0 0; font-family: \'Cormorant Garamond\', serif; font-weight: 500; font-size: 32px; color: #F5F3EE">%s</h2>'
CATNAME = dict(CATEGORIES)


def esc(t):
    return html.escape(t, quote=False)


# ---------- one page per peptide ----------
for p in P:
    n = esc(p["name"])
    related = [q for q in P if q["cat"] == p["cat"] and q["slug"] != p["slug"]][:6]
    faqs = [("Is %s FDA approved?" % p["name"], p["legal"]),
            ("What does the research show about %s?" % p["name"], p["research"]),
            ("How is %s thought to work?" % p["name"], p["how"]),
            ("Does Luxury Medical Group offer %s?" % p["name"],
             "Our providers consider %s only where it is legally available and clinically appropriate for you. Book a free consultation to discuss your goals." % p["name"])]
    srcs = SOURCES.get(p["slug"], []) + [("PubMed: published research on %s" % p["name"], "https://pubmed.ncbi.nlm.nih.gov/?term=" + p["name"].replace(" ", "+").replace("+", "%2B") if False else "https://pubmed.ncbi.nlm.nih.gov/?term=" + "+".join(p["name"].replace("+", " ").split())), GENERAL_SOURCE]
    body = []
    body.append('<article style="max-width: 820px; margin: 0 auto; padding: 32px 32px 88px; display: flex; flex-direction: column; gap: 20px; font-size: 17px; color: #D9D5CC">')
    body.append('<nav aria-label="Breadcrumb" style="font-size: 13px; color: #8E8A82"><a href="Main.dc.html" style="color: #A8A49C; text-decoration: none">Home</a> / <a href="PeptideLibrary.dc.html" style="color: #A8A49C; text-decoration: none">Peptide library</a> / %s</nav>' % n)
    body.append('<span style="color: #C9A45C; font-size: 12px; letter-spacing: 0.24em; text-transform: uppercase">%s</span>' % esc(CATNAME[p["cat"]]))
    body.append('<h1 style="margin: 0; font-family: \'Cormorant Garamond\', serif; font-weight: 500; font-size: 52px; line-height: 1.08; color: #F5F3EE">%s: what it is, how it works and what the research shows</h1>' % n)
    body.append(badge(p["status"]))
    body.append('<span style="font-size: 14px; color: #A8A49C">Also known as %s · Written by the Luxury Medical Group editorial team · Updated December 14, 2026</span>' % esc(p["aka"]))
    body.append('<aside aria-label="Quick answer" style="background: #121211; border: 1px solid #C9A45C; padding: 24px 28px; display: flex; flex-direction: column; gap: 8px">'
                '<strong style="color: #C9A45C; font-size: 12px; letter-spacing: 0.2em; text-transform: uppercase">Quick answer</strong>'
                '<p style="margin: 0; color: #F5F3EE">%s %s</p></aside>' % (esc(p["what"]), esc(p["research"].split(". ")[0].rstrip(".") + ".")))
    body.append(H2 % ("what", "What is %s?" % n))
    body.append('<p style="margin: 0">%s</p>' % esc(p["what"]))
    body.append(H2 % ("how", "How %s is thought to work" % n))
    body.append('<p style="margin: 0">%s</p>' % esc(p["how"]))
    body.append(H2 % ("research", "What the research shows"))
    body.append('<p style="margin: 0">%s</p>' % esc(p["research"]))
    body.append(H2 % ("status", "Regulatory status"))
    body.append('<p style="margin: 0">%s</p>' % esc(p["legal"]))
    body.append('<p style="margin: 0; font-size: 15px; color: #A8A49C">This page is educational and does not include dosing. Any use of %s is decided with a licensed provider after a medical evaluation.</p>' % n)
    body.append('<div style="display: flex; flex-wrap: wrap; gap: 14px"><a href="Main.dc.html#book" style="background: #C9A45C; color: #0B0B0C; text-decoration: none; font-weight: 600; padding: 16px 26px">Book a free consultation</a>'
                '<a href="PeptideLibrary.dc.html" style="border: 1px solid #C9A45C; color: #F5F3EE; text-decoration: none; padding: 15px 26px">Back to the peptide library</a></div>')
    body.append(H2 % ("faq", "%s FAQ" % n))
    for i, (q, a) in enumerate(faqs):
        body.append('<details%s style="border-bottom: 1px solid #2A2722; padding: 16px 0"><summary style="font-weight: 500; color: #F5F3EE">%s</summary><p style="margin: 10px 0 0">%s</p></details>' % (" open" if i == 0 else "", esc(q), esc(a)))
    if related:
        body.append(H2 % ("related", "Related peptides"))
        body.append('<div style="display: flex; flex-wrap: wrap; gap: 10px">' + "".join(
            '<a href="../%s/" style="border: 1px solid #3A362F; color: #D9D5CC; text-decoration: none; padding: 10px 16px; font-size: 14px">%s</a>' % (q["slug"], esc(q["name"])) for q in related) + '</div>')
    body.append('<section aria-label="Sources" style="margin-top: 18px; font-size: 13px; color: #8E8A82; display: flex; flex-direction: column; gap: 4px"><strong style="color: #A8A49C">Sources</strong>'
                + "".join('<a href="%s">%s</a>' % (u, esc(t)) for t, u in srcs)
                + '<span>This page is educational and is not medical advice.</span></section>')
    body.append('</article>')
    doc = HEAD % ("Peptide library: " + p["name"]) + "\n".join(body) + TAIL % 3400
    with open(os.path.join(PEP_DIR, "Pep_%s.dc.html" % p["slug"].replace("-", "_").replace("+", "")), "w", encoding="utf-8") as f:
        f.write(doc)

# ---------- library index artboard ----------
parts = []
parts.append('<section style="max-width: 1240px; margin: 0 auto; padding: 88px 32px 40px; display: flex; flex-direction: column; gap: 18px">')
parts.append('<span style="color: #C9A45C; font-size: 12px; letter-spacing: 0.24em; text-transform: uppercase">Peptide library</span>')
parts.append('<h1 style="margin: 0; font-family: \'Cormorant Garamond\', serif; font-weight: 500; font-size: 60px; line-height: 1.05; max-width: 900px">The peptide library: research, status and evidence for every peptide we offer</h1>')
parts.append('<p style="margin: 0; font-size: 18px; color: #D9D5CC; max-width: 820px">An evidence-graded guide to %d peptides and related compounds: what each one is, how it is thought to work, what human and animal research shows, and its current regulatory status. Every option is considered by our providers only where legally available and clinically appropriate.</p>' % len(P))
legend = "".join('<span style="display: inline-flex; align-items: center; gap: 8px; font-size: 13px; color: #A8A49C"><span aria-hidden="true" style="width: 9px; height: 9px; border-radius: 50%%; background: %s"></span>%s</span>' % (BADGE_COLORS[k], v) for k, v in STATUS_LABEL.items())
parts.append('<div aria-label="Evidence key" style="display: flex; flex-wrap: wrap; gap: 10px 22px; padding-top: 8px">%s</div>' % legend)
nav = "".join('<a href="#%s" style="border: 1px solid #3A362F; color: #D9D5CC; text-decoration: none; padding: 9px 16px; font-size: 13px">%s</a>' % (k, esc(v)) for k, v in CATEGORIES if any(p["cat"] == k for p in P))
parts.append('<nav aria-label="Categories" style="display: flex; flex-wrap: wrap; gap: 8px; padding-top: 8px">%s</nav>' % nav)
parts.append('</section>')
for k, v in CATEGORIES:
    items = [p for p in P if p["cat"] == k]
    if not items:
        continue
    parts.append('<section id="%s" style="max-width: 1240px; margin: 0 auto; padding: 40px 32px; display: flex; flex-direction: column; gap: 20px">' % k)
    parts.append('<h2 style="margin: 0; font-family: \'Cormorant Garamond\', serif; font-weight: 500; font-size: 36px">%s</h2>' % esc(v))
    parts.append('<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px">')
    for p in items:
        c = BADGE_COLORS[p["status"]]
        parts.append('<a href="%s/" style="background: #121211; border: 1px solid #2A2722; padding: 24px; text-decoration: none; color: #F5F3EE; display: flex; flex-direction: column; gap: 8px">'
                     '<span style="display: inline-flex; align-items: center; gap: 7px; font-size: 11px; letter-spacing: 0.1em; text-transform: uppercase; color: %s"><span aria-hidden="true" style="width: 7px; height: 7px; border-radius: 50%%; background: %s"></span>%s</span>'
                     '<span style="font-family: \'Cormorant Garamond\', serif; font-size: 24px; font-weight: 600">%s</span>'
                     '<span style="color: #A8A49C; font-size: 14px">%s</span></a>' % (p["slug"], c, c, STATUS_LABEL[p["status"]], esc(p["name"]), esc(p["what"] if len(p["what"]) <= 130 else p["what"][:127].rsplit(" ", 1)[0] + "…")))
    parts.append('</div></section>')
parts.append('<section style="background: #121211; border-top: 1px solid #2A2722"><div style="max-width: 900px; margin: 0 auto; padding: 72px 32px; display: flex; flex-direction: column; gap: 14px">'
             '<h2 style="margin: 0; font-family: \'Cormorant Garamond\', serif; font-weight: 500; font-size: 36px">How to read this library</h2>'
             '<p style="margin: 0; color: #D9D5CC">Each entry separates FDA-approved uses, approvals outside the U.S., formal clinical trials and early laboratory or animal research. Animal results do not always carry over to people, and no page includes dosing. Your provider decides what fits your plan after a medical evaluation.</p>'
             '<a href="Main.dc.html#book" style="align-self: flex-start; background: #C9A45C; color: #0B0B0C; text-decoration: none; font-weight: 600; padding: 16px 26px">Book a free consultation</a></div></section>')
doc = HEAD % "Peptide library" + "\n".join(parts) + TAIL % 6200
with open(os.path.join(PROJECT, "PeptideLibrary.dc.html"), "w", encoding="utf-8") as f:
    f.write(doc)

manifest = [{"slug": p["slug"], "file": "Pep_%s.dc.html" % p["slug"].replace("-", "_").replace("+", ""), "name": p["name"],
             "desc": p["what"][:150], "cat": CATNAME[p["cat"]]} for p in P]
with open(os.path.join(PEP_DIR, "manifest.json"), "w") as f:
    json.dump(manifest, f, indent=1)
print(len(P), "peptides written")
