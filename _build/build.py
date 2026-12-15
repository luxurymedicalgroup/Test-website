#!/usr/bin/env python3
"""Turn the LMG design-canvas pages (.dc.html) into a static website.

Usage: python3 build.py SRC_DIR OUT_DIR [--production]
Without --production every page is noindex and robots.txt blocks crawlers (safe preview).
"""
import html
import json
import os
import re
import shutil
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
PRODUCTION = "--production" in sys.argv
SITE = "https://www.luxurymedicalgroup.com"
LOGO_SRC = {
    "/_blob/3d86838a015f6870df5cab18a353e996": "assets/lmg-mark.png",
    "/_blob/2dfe814760a78ba187c5703c15df6102": "assets/lmg-logo-full.png",
    "/_blob/f8046e594c42d21d82ecf526c3682204": "assets/lmg-wordmark.png",
    "/_blob/57f957bdc34ee36ccad8e4ee19ca49cc": "assets/img/dr-hill.jpg",
    "/_blob/13305fa522bec8fc082ffa58e23d450f": "assets/img/chandler-phillips.jpg",
    "/_blob/da8242336dd13aecc0f62bb63ebee4f0": "assets/img/nicole-reinhardt.jpg",
    "/_blob/18463938aed40ed22696727bdc1ecf2a": "assets/img/lmg-launch-poster.jpg",
    "/_blob/9fad73bf716936d8ea61ed299ac42d35": "assets/video/lmg-launch.mp4",
    "/_blob/ecea9d0cc1467ae0773cfae8c9caf902": "assets/video/lmg-hero.mp4",
    "/_blob/a3ffe332bf90e3cd714734f3bff5e351": "assets/img/lmg-hero-poster.jpg",
}

PAGES = {
    "Main.dc.html": ("", "Concierge Weight Management & Longevity Care | Luxury Medical Group",
        "Physician-guided weight management, peptide therapy and hormone care by telehealth nationwide. Based in Denver, Colorado. Book a free consultation."),
    "WeightManagement.dc.html": ("medical-weight-loss/", "Medical Weight Loss by Telehealth | Physician-Guided | Luxury Medical Group",
        "Physician-guided medical weight management with GLP-1 medicine when clinically appropriate, monthly check-ins and concierge support. Nationwide from Denver."),
    "Memberships.dc.html": ("memberships-pricing/", "Concierge Wellness Membership Pricing ($499-$999/mo) | Luxury Medical Group",
        "Compare Luxury Medical Group memberships from $499 to $999 per month. Provider evaluation, weekly care coordinator check-ins and concierge support. Lab panel: one-time $300."),
    "About.dc.html": ("about/", "About Us and Our Physician | Luxury Medical Group",
        "Meet Dr. James O. Hill II, DO, medical director, and founders Chandler Phillips and Nicole Reinhardt of Luxury Medical Group in Denver, Colorado."),
    "FirstResponders.dc.html": ("first-responders/", "First Responder Wellness Program | 20% Off | Luxury Medical Group",
        "Physician-guided wellness for police, fire, EMS, dispatch, corrections and veterans, with 20% off memberships. Founded by a former SWAT officer."),
    "Locations.dc.html": ("locations/", "Locations: Denver, Colorado and Nationwide Telehealth | Luxury Medical Group",
        "Based in Denver and serving Castle Rock, Parker, Lone Tree, Colorado Springs and patients in all 50 states by telehealth."),
    "Learn.dc.html": ("learn/", "Learning Center: Metabolic Health and Healthy Aging | Luxury Medical Group",
        "Physician-reviewed articles on weight management, GLP-1 medicines, peptides, recovery and healthy aging."),
    "RetatrutideArticle.dc.html": ("learn/retatrutide-fda-approval-status/", "Retatrutide FDA Approval Status, Results & Availability (2026) | LMG",
        "Is retatrutide FDA approved? When it may be available, how it compares with tirzepatide and semaglutide, side effects, and options you can start today."),
    "Partners.dc.html": ("partners/", "Partner with Luxury Medical Group | Peptide & GLP-1 Programs for Clinics",
        "Physician-guided peptide and GLP-1 programs for medical practices, med spas, chiropractors, red light studios, gyms and wellness businesses."),
    "Calculator.dc.html": ("patient-tools/dosing-calculator/", "Dosing Calculator for Members | Luxury Medical Group",
        "Converts a provider-prescribed dose into volume and syringe units. For current members only."),
}
NOINDEX_ALWAYS = {"Calculator.dc.html"}


def read(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read()


def body_of(src):
    m = re.search(r"<x-dc>(.*)</x-dc>", src, re.S)
    inner = m.group(1)
    inner = re.sub(r"<helmet>.*?</helmet>", "", inner, flags=re.S)
    return inner.strip()


def rel(from_path, to_path):
    depth = from_path.count("/")
    prefix = "../" * depth
    return (prefix + to_path) if (prefix + to_path) else "./"


def fix_links(markup, page_path):
    def repl(m):
        target, frag = m.group(1), m.group(2) or ""
        dest = PAGES[target][0]
        url = rel(page_path, dest) or "./"
        return 'href="%s%s"' % (url, frag)
    markup = re.sub(r'href="([A-Za-z]+\.dc\.html)(#[\w-]+)?"', repl, markup)
    for blob, asset in LOGO_SRC.items():
        markup = markup.replace(blob, rel(page_path, asset))
    return markup


def sc_for(markup, items_html):
    """Replace the first <sc-for> block with rendered html."""
    return re.sub(r"<sc-for[^>]*>.*?</sc-for>", lambda m: items_html, markup, count=1, flags=re.S)


def template_of(markup):
    m = re.search(r"<sc-for[^>]*>(.*?)</sc-for>", markup, re.S)
    return m.group(1).strip()


def fill(tpl, var, item):
    def repl(m):
        key = m.group(1)
        return html.escape(str(item[key]) if isinstance(item, dict) else str(item))
    if isinstance(item, dict):
        return re.sub(r"\{\{\s*%s\.(\w+)\s*\}\}" % var, repl, tpl)
    return re.sub(r"\{\{\s*%s\s*\}\}" % var, html.escape(str(item)), tpl)


STATES = ['Alabama','Alaska','Arizona','Arkansas','California','Colorado','Connecticut','Delaware','Florida','Georgia','Hawaii','Idaho','Illinois','Indiana','Iowa','Kansas','Kentucky','Louisiana','Maine','Maryland','Massachusetts','Michigan','Minnesota','Mississippi','Missouri','Montana','Nebraska','Nevada','New Hampshire','New Jersey','New Mexico','New York','North Carolina','North Dakota','Ohio','Oklahoma','Oregon','Pennsylvania','Rhode Island','South Carolina','South Dakota','Tennessee','Texas','Utah','Vermont','Virginia','Washington','West Virginia','Wisconsin','Wyoming']
CO = [("Denver", "Headquarters and telehealth"), ("Castle Rock", "Douglas County"), ("Parker", "Douglas County"), ("Lone Tree", "Douglas County"), ("Colorado Springs", "El Paso County")]
PARTNER_TYPES = [
    ("Medical and family practices", "Add metabolic and longevity care without building it in-house."),
    ("Med spas", "Pair aesthetic services with physician-guided wellness."),
    ("Chiropractors and physical therapists", "Support recovery and body composition for your patients."),
    ("Red light and recovery studios", "Extend your recovery offering with clinical care."),
    ("Gyms, Pilates and private clubs", "Give members a trusted medical partner."),
    ("Corporate and first responder groups", "Wellness programs for teams and departments."),
]
ARTICLES = [
    ("Weight management", "Retatrutide: FDA approval status, results and when it may be available", 9, "RetatrutideArticle.dc.html"),
    ("Weight management", "How GLP-1 medicines work, explained by a physician", 6, None),
    ("Weight management", "What concierge weight loss costs, and what is included", 5, None),
    ("Healthy aging", "Which biomarkers matter most after 40", 7, None),
    ("Recovery", "Sleep, shift work and metabolism: what the research shows", 8, None),
    ("Peptides", "Peptide therapy: what is proven, what is early and what is hype", 9, None),
    ("First responders", "A wellness plan for 24-hour shifts", 6, None),
]
TOPICS = ["All", "Weight management", "Peptides", "Healthy aging", "Recovery", "First responders"]


def render_page(name, markup):
    if name == "Locations.dc.html":
        tpl = template_of(markup)
        markup = sc_for(markup, "\n".join(fill(tpl, "c", {"name": n, "line": l}) for n, l in CO))
        tpl = template_of(markup)
        markup = sc_for(markup, "\n".join(fill(tpl, "s", s) for s in STATES))
    elif name == "Partners.dc.html":
        tpl = template_of(markup)
        markup = sc_for(markup, "\n".join(fill(tpl, "t", {"name": n, "line": l}) for n, l in PARTNER_TYPES))
        markup = markup.replace('<form style=', '<form data-demo-form style=')
    elif name == "Learn.dc.html":
        btn_tpl = template_of(markup)
        btns = []
        for t in TOPICS:
            on = t == "All"
            b = btn_tpl.replace('onClick="{{t.pick}}" ', 'data-topic="%s" ' % html.escape(t))
            b = b.replace('{{t.on}}', 'true' if on else 'false').replace('style="{{t.style}}"', 'class="topic-btn"')
            btns.append(b.replace('{{t.name}}', html.escape(t)))
        markup = sc_for(markup, "\n".join(btns))
        card_tpl = template_of(markup)
        cards = []
        for topic, title, read_min, href in ARTICLES:
            c = fill(card_tpl, "a", {"topic": topic, "title": title, "read": read_min, "href": href or "#"})
            c = c.replace("<a href=", '<a data-topic="%s" href=' % html.escape(topic), 1)
            cards.append(c)
        markup = sc_for(markup, "\n".join(cards))
        markup = re.sub(r'href="(RetatrutideArticle\.dc\.html)"', r'href="\1"', markup)
    elif name == "Calculator.dc.html":
        for field, val in (("mg", "10"), ("ml", "2"), ("dose", "0.5")):
            markup = markup.replace('value="{{%s}}" onChange="{{set%s}}"' % (field, field.capitalize()),
                                    'id="calc-%s" value="%s" step="any" min="0"' % (field, val))
        for out in ("conc", "vol", "units", "doses"):
            markup = markup.replace("{{%s}}" % out, '<span id="calc-%s">–</span>' % out)
    else:
        markup = markup.replace('<form style=', '<form data-demo-form style=')
    if name == "Main.dc.html":
        markup = markup.replace('<form style=', '<form data-demo-form style=')
    if "{{" in markup:
        raise SystemExit("Unrendered template value left in %s" % name)
    return markup


def faq_schema(markup):
    pairs = re.findall(r"<summary[^>]*>(.*?)</summary>\s*<p[^>]*>(.*?)</p>", markup, re.S)
    if not pairs:
        return None
    strip = lambda s: re.sub(r"<[^>]+>", "", s).strip()
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}}
        for q, a in pairs]}


ORG = {
    "@type": ["MedicalClinic", "Organization"], "@id": SITE + "/#org", "name": "Luxury Medical Group",
    "url": SITE + "/", "logo": SITE + "/assets/lmg-logo-full.png", "telephone": "+1-720-615-8162",
    "email": "lmg@luxurymedicalgroup.com",
    "address": {"@type": "PostalAddress", "addressLocality": "Denver", "addressRegion": "CO", "addressCountry": "US"},
    "areaServed": {"@type": "Country", "name": "United States"},
    "medicalSpecialty": ["Obesity medicine", "Preventive medicine"],
    "founder": [{"@type": "Person", "name": "Chandler Phillips", "jobTitle": "Co-founder, Certified Peptide Specialist"}, {"@type": "Person", "name": "Nicole Reinhardt", "jobTitle": "Co-founder, Certified Peptide Specialist"}],
    "sameAs": [],
}
PHYSICIAN = {"@type": "Physician", "@id": SITE + "/about/#dr-hill", "name": "Dr. James O. Hill II, DO",
             "medicalSpecialty": "Emergency medicine", "worksFor": {"@id": SITE + "/#org"}}


def schema_for(name, path, title, desc, markup):
    url = SITE + "/" + path
    graph = []
    if name == "Main.dc.html":
        graph += [ORG, PHYSICIAN]
    elif name == "About.dc.html":
        graph += [ORG, PHYSICIAN]
    elif name == "RetatrutideArticle.dc.html":
        graph.append({"@type": "MedicalWebPage", "headline": title, "url": url, "description": desc,
                      "dateModified": "2026-12-14", "about": {"@type": "Drug", "name": "Retatrutide"},
                      "reviewedBy": {"@id": PHYSICIAN["@id"]}, "publisher": {"@id": ORG["@id"]}})
    elif name in ("WeightManagement.dc.html", "Memberships.dc.html", "Partners.dc.html", "FirstResponders.dc.html"):
        svc = {"@type": "Service", "name": re.sub(r"\s*\|.*", "", title), "provider": {"@id": ORG["@id"]},
               "areaServed": "US", "url": url}
        if name == "Memberships.dc.html":
            svc["offers"] = [{"@type": "Offer", "name": n, "price": p, "priceCurrency": "USD"} for n, p in
                             (("Triple Stack", "499"), ("Quad Stack", "699"), ("Silver", "699"), ("Gold", "799"), ("Platinum", "999"), ("Lab panel (one-time purchase)", "300"))]
        graph.append(svc)
    if path:
        crumbs = [("Home", SITE + "/")]
        if path.startswith("learn/") and path != "learn/":
            crumbs.append(("Learn", SITE + "/learn/"))
        crumbs.append((re.sub(r"\s*[|:].*", "", title), url))
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]})
    faq = faq_schema(markup)
    if faq:
        graph.append(faq)
    return {"@context": "https://schema.org", "@graph": graph}


SCRIPT = """<script>
document.querySelectorAll('video[autoplay]').forEach(function(v){v.muted=true;var p=v.play();if(p&&p.catch){p.catch(function(){});}});
document.querySelectorAll('form[data-demo-form]').forEach(function(f){f.addEventListener('submit',function(e){e.preventDefault();});
 f.querySelectorAll('button').forEach(function(b){b.addEventListener('click',function(){b.textContent='Preview only: connect this form to your booking system';});});});
var btns=document.querySelectorAll('.topic-btn');
btns.forEach(function(b){b.addEventListener('click',function(){var t=b.getAttribute('data-topic');
 btns.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false');});
 document.querySelectorAll('a[data-topic]').forEach(function(c){c.style.display=(t==='All'||c.getAttribute('data-topic')===t)?'':'none';});});});
var mg=document.getElementById('calc-mg');
if(mg){var ml=document.getElementById('calc-ml'),dose=document.getElementById('calc-dose');
 function r(n,d){return (Math.round(n*Math.pow(10,d))/Math.pow(10,d)).toString();}
 function calc(){var a=parseFloat(mg.value),b=parseFloat(ml.value),c=parseFloat(dose.value),ok=a>0&&b>0&&c>0;
  var conc=ok?a/b:0,vol=ok?c/conc:0;
  document.getElementById('calc-conc').textContent=ok?r(conc,2):'–';
  document.getElementById('calc-vol').textContent=ok?r(vol,3):'–';
  document.getElementById('calc-units').textContent=ok?r(vol*100,1):'–';
  document.getElementById('calc-doses').textContent=ok?Math.floor(a/c).toString():'–';}
 [mg,ml,dose].forEach(function(i){i.addEventListener('input',calc);});calc();}
</script>"""

CSS = """*{box-sizing:border-box}
body{margin:0;background:#0B0B0C}
a{color:#C9A45C}a:hover{color:#E2C68A}
details summary{cursor:pointer;list-style:none}
details summary::-webkit-details-marker{display:none}
img{max-width:100%}
.topic-btn{min-height:44px;padding:10px 18px;font:500 14px Inter,sans-serif;cursor:pointer;border:1px solid #3A362F;background:transparent;color:#D9D5CC}
.topic-btn[aria-pressed="true"]{border-color:#C9A45C;background:#C9A45C;color:#0B0B0C}
[data-picture-slot]{position:relative}
.preview-bar{background:#C9A45C;color:#0B0B0C;font:600 13px Inter,sans-serif;text-align:center;padding:8px 16px}
@media (max-width:640px){h1{font-size:40px!important;line-height:1.1!important}h2{font-size:32px!important}
 form[style*="grid-template-columns: repeat(2"]{grid-template-columns:1fr!important}}
"""


def page_html(name, path, title, desc, content):
    robots = "noindex, nofollow" if (not PRODUCTION or name in NOINDEX_ALWAYS) else "index, follow"
    schema = schema_for(name, path, title, desc, content)
    css_href = rel(path, "assets/site.css")
    icon = rel(path, "assets/lmg-mark.png")
    bar = "" if PRODUCTION else '<div class="preview-bar">Preview site: not the live Luxury Medical Group website. Bracketed items still need confirming.</div>\n'
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}/assets/lmg-logo-full.png">
<meta name="theme-color" content="#0B0B0C">
<link rel="icon" href="{icon}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&amp;family=Inter:wght@400;500;600&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="{css}">
<script type="application/ld+json">{schema}</script>
</head>
<body>
{bar}{content}
{script}
</body>
</html>
""".format(title=html.escape(title), desc=html.escape(desc), robots=robots, url=SITE + "/" + path, site=SITE,
           icon=icon, css=css_href, schema=json.dumps(schema, ensure_ascii=False), bar=bar, content=content, script=SCRIPT)


def main():
    header = body_of(read("Header.dc.html"))
    footer = body_of(read("Footer.dc.html"))
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    with open(os.path.join(OUT, "assets", "site.css"), "w") as f:
        f.write(CSS)
    for asset in LOGO_SRC.values():
        os.makedirs(os.path.dirname(os.path.join(OUT, asset)), exist_ok=True)
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), asset), os.path.join(OUT, asset))
    for name, (path, title, desc) in PAGES.items():
        content = body_of(read(name))
        content = re.sub(r'<dc-import name="Header"[^>]*></dc-import>', header, content)
        content = re.sub(r'<dc-import name="Footer"[^>]*></dc-import>', footer, content)
        content = render_page(name, content)
        content = fix_links(content, path)
        out_dir = os.path.join(OUT, path)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(page_html(name, path, title, desc, content))
    # 404
    with open(os.path.join(OUT, "404.html"), "w", encoding="utf-8") as f:
        f.write(page_html("404", "", "Page not found | Luxury Medical Group", "This page could not be found.",
                          fix_links(header, "") + '<main style="max-width:900px;margin:0 auto;padding:120px 32px;color:#F5F3EE;font-family:Inter,sans-serif"><h1 style="font-family:\'Cormorant Garamond\',serif;font-weight:500;font-size:56px;margin:0 0 16px">Page not found</h1><p style="color:#D9D5CC">The page you are looking for has moved. <a href="/">Return home</a>.</p></main>'))
    # sitemap, robots, llms
    urls = [p for n, (p, _, _) in PAGES.items() if n not in NOINDEX_ALWAYS]
    with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for p in urls:
            f.write("  <url><loc>%s/%s</loc><lastmod>2026-12-14</lastmod></url>\n" % (SITE, p))
        f.write("</urlset>\n")
    with open(os.path.join(OUT, "robots.txt"), "w") as f:
        if PRODUCTION:
            f.write("User-agent: *\nAllow: /\nDisallow: /patient-tools/\n\nSitemap: %s/sitemap.xml\n" % SITE)
        else:
            f.write("# Preview build: keep crawlers out. Run build.py --production for the live site.\nUser-agent: *\nDisallow: /\n")
    with open(os.path.join(OUT, "llms.txt"), "w") as f:
        f.write("# Luxury Medical Group\n\n> Physician-guided concierge wellness clinic based in Denver, Colorado, providing medical weight management, peptide therapy and hormone care by telehealth across the United States. Medical director: Dr. James O. Hill II, DO. Memberships $499-$999 per month; lab panel is a one-time $300 purchase. Cash-pay.\n\n## Key pages\n")
        for n, (p, t, d) in PAGES.items():
            if n in NOINDEX_ALWAYS:
                continue
            f.write("- [%s](%s/%s): %s\n" % (re.sub(r"\s*\|.*", "", t), SITE, p, d))
    open(os.path.join(OUT, ".nojekyll"), "w").close()


main()
