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
    "/_blob/ea142eea1de6aef4bd2acdf7f61f8e8e": "assets/img/lmg-clinic-partnership.jpg",
    "/_blob/74a3ae80d644aead1860ca7fda2ef0ac": "assets/img/lmg-glp1-playbook-cover.jpg",
    "/_blob/bb75dd2d09afe1c26d55365e1c120297": "assets/guides/lmg-glp1-strength-protein-playbook.pdf",
}

PAGES = {
    "Main.dc.html": ("", "Concierge Weight Management & Longevity Care | Luxury Medical Group",
        "Team-guided weight management, peptide therapy and hormone support by telehealth nationwide, cold-shipped to your home. Based in Denver, Colorado. Book a free consultation."),
    "WeightManagement.dc.html": ("medical-weight-loss/", "Medical Weight Loss by Telehealth | Team-Guided | Luxury Medical Group",
        "Team-guided medical weight management with GLP-1 medicine when clinically appropriate, monthly check-ins and concierge support. Nationwide from Denver."),
    "Memberships.dc.html": ("memberships-pricing/", "Concierge Wellness Membership Pricing ($499-$999/mo) | Luxury Medical Group",
        "Compare Luxury Medical Group memberships from $499 to $999 per month. Provider evaluation, weekly care coordinator check-ins and concierge support. Lab panel: one-time $300."),
    "About.dc.html": ("about/", "About Us and Our Physician | Luxury Medical Group",
        "Meet Dr. James O. Hill II, DO, medical director, and founders Chandler Phillips and Nicole Reinhardt of Luxury Medical Group in Denver, Colorado."),
    "FirstResponders.dc.html": ("first-responders/", "First Responder Wellness Program | 20% Off | Luxury Medical Group",
        "Team-guided wellness for police, fire, EMS, dispatch, corrections and veterans, with 20% off memberships. Founded by a former SWAT officer."),
    "Locations.dc.html": ("locations/", "Locations: Colorado, All 50 States & International | Luxury Medical Group",
        "Based in Denver and serving Colorado Springs, Fort Collins, Aspen, Vail, Castle Rock, Lone Tree, Parker, all 50 states by telehealth, and international clients where legally permitted."),
    "Learn.dc.html": ("learn/", "Learning Center: Metabolic Health and Healthy Aging | Luxury Medical Group",
        "Research-backed articles on weight management, GLP-1 medicines, peptides, recovery and healthy aging."),
    "RetatrutideArticle.dc.html": ("learn/retatrutide-fda-approval-status/", "Retatrutide FDA Approval Status, Results & Availability (2026) | LMG",
        "Is retatrutide FDA approved? When it may be available, how it compares with tirzepatide and semaglutide, side effects, and options you can start today."),
    "PeptidesArticle.dc.html": ("learn/glp-1-and-peptides-research/", "GLP-1s and Peptides: What the Research Says About Combining Them | LMG",
        "What large trials show about combining GLP-1s with other hormone peptides, what is still early research, and how a provider decides what fits your plan."),
    "ExerciseArticle.dc.html": ("learn/exercise-and-nutrition-on-glp-1/", "Why Exercise and Diet Matter on GLP-1s: Protect Muscle and Keep Results | LMG",
        "How strength training and protein protect muscle on semaglutide and tirzepatide, with a simple weekly plan and protein targets."),
    "RecoveryService.dc.html": ("injury-recovery/", "Injury Recovery & Peptide Therapy | Team-Guided | Luxury Medical Group",
        "Team-guided injury recovery for athletes, first responders and active adults: evaluation, a return-to-activity plan, nutrition, sleep and peptide options reviewed by your peptide specialist."),
    "PeptidesRecoveryArticle.dc.html": ("learn/peptides-injury-recovery/", "How Peptides May Support Injury Healing: BPC-157, TB-500 & GHK-Cu Research | LMG",
        "How BPC-157, thymosin beta-4 (TB-500) and GHK-Cu are thought to support tissue repair, what animal and human studies show, and what is proven to speed recovery."),
    "PerformanceService.dc.html": ("performance/", "Performance Optimization | Team-Guided Energy, Strength & Body Composition | LMG",
        "Luxury Medical Group team-guided performance plans for athletes, executives and first responders: evaluation, optional labs, strength, nutrition, sleep and peptides reviewed by your peptide specialist."),
    "FAQHub.dc.html": ("faq/", "Frequently Asked Questions | Luxury Medical Group",
        "47 answers about Luxury Medical Group: pricing, weight management, GLP-1s, peptides, injury recovery, cold shipping, locations and membership."),
    "SemaVsTirzArticle.dc.html": ("learn/semaglutide-vs-tirzepatide/", "Semaglutide vs Tirzepatide (2026): Results, Side Effects & Cost | LMG",
        "Tirzepatide produced 20.2% vs 13.7% weight loss in the head-to-head SURMOUNT-5 trial. Compare mechanism, side effects and 2026 cash prices."),
    "WeightLossCostArticle.dc.html": ("learn/concierge-weight-loss-cost/", "How Much Does Concierge Weight Loss Cost in 2026? | Luxury Medical Group",
        "Concierge medical weight loss pricing from $179 to $999 per month, what is included, how it compares with brand self-pay prices and what to ask."),
    "PeptideCostArticle.dc.html": ("learn/peptide-therapy-cost/", "How Much Does Peptide Therapy Cost? | Luxury Medical Group",
        "Peptide therapy memberships from $499 to $999 per month, what drives cost and how to judge peptide quality and evidence."),
    "ConciergeVsAppsArticle.dc.html": ("learn/concierge-vs-glp-1-apps/", "Concierge Weight Loss vs GLP-1 Telehealth Apps | Luxury Medical Group",
        "How concierge medical weight loss compares with GLP-1 telehealth apps on care team, check-ins, scope and price."),
    "BPCvsTBArticle.dc.html": ("learn/bpc-157-vs-tb-500/", "BPC-157 vs TB-500: Differences & Research | Luxury Medical Group",
        "How BPC-157 and TB-500 differ, what animal and human research shows, and whether they are combined."),
    "MitochondriaArticle.dc.html": ("learn/mitochondria-and-longevity/", "Mitochondria and Longevity: Why Healthy Aging Starts in the Cell | LMG",
        "What mitochondria do, why researchers list their decline as a hallmark of aging, and how exercise, sleep and metabolic health help them adapt."),
    "SkinHealthArticle.dc.html": ("learn/skin-health-cells-and-gut/", "Skin Health From the Inside Out: Healthy Cells and the Gut-Skin Axis | LMG",
        "How skin cell mitochondria, collagen and the gut-skin axis shape skin aging, plus a practical plan for skin health from the inside out."),
    "FRShiftWorkArticle.dc.html": ("learn/first-responder-shift-work-sleep/", "Shift Work, Sleep & Metabolism for First Responders | Luxury Medical Group",
        "How night and rotating shifts affect sleep, weight and metabolism, and a practical health plan for police, fire and EMS."),
    "FRInjuryArticle.dc.html": ("learn/first-responder-injury-recovery/", "Recovering From Duty Injuries: Police, Fire & EMS Guide | Luxury Medical Group",
        "The most common first responder injuries and what speeds recovery: diagnosis, progressive loading, sleep, nutrition and return-to-duty planning."),
    "FRDeptArticle.dc.html": ("learn/first-responder-department-wellness/", "Building a First Responder Department Wellness Program | Luxury Medical Group",
        "The components of a confidential, non-punitive first responder wellness program and how Luxury Medical Group supports departments."),
    "Partners.dc.html": ("partners/", "Partner with Luxury Medical Group | Peptide & GLP-1 Programs for Clinics",
        "Team-guided peptide and GLP-1 programs for medical practices, med spas, chiropractors, red light studios, gyms and wellness businesses."),
    "Calculator.dc.html": ("patient-tools/dosing-calculator/", "Dosing Calculator for Members | Luxury Medical Group",
        "Converts a provider-prescribed dose into volume and syringe units. For current members only."),
}
PAGES["Quiz.dc.html"] = ("eligibility-quiz/", "Eligibility Quiz: Find Your Program in 2 Minutes | Luxury Medical Group",
    "Answer six quick questions to see which Luxury Medical Group program and membership fit your goals, then book a free consultation.")
PAGES["Walkthrough.dc.html"] = ("membership-experience/", "A Day in Your Membership: Concierge Care, Week by Week | Luxury Medical Group",
    "See exactly how a Luxury Medical Group membership works: weekly care coordinator check-ins, cold-shipped delivery and a team that replies in 1 hour or less, 8 AM to 11 PM, 7 days a week.")
PAGES["Guide.dc.html"] = ("glp-1-strength-guide/", "Free GLP-1 Strength & Protein Playbook (PDF) | Luxury Medical Group",
    "Free 4-page guide for semaglutide and tirzepatide patients: daily protein targets, a beginner strength plan and a printable habit tracker.")
PAGES["SafetyArticle.dc.html"] = ("safety-and-eligibility/", "Treatment Safety & Eligibility: GLP-1 and Peptides | Luxury Medical Group",
    "Who qualifies for GLP-1 weight loss medicine, who should not take it, common side effects, when to get help and how peptides are evaluated at Luxury Medical Group.")
PAGES["EditorialArticle.dc.html"] = ("editorial-policy/", "Editorial & Medical Content Policy | Luxury Medical Group",
    "How Luxury Medical Group researches, writes, updates and corrects its educational health content.")
PAGES["DrHill.dc.html"] = ("about/dr-james-hill/", "Dr. James O. Hill II, DO | Medical Director | Luxury Medical Group",
    "Dr. James O. Hill II, DO, is a board-certified emergency physician, U.S. Army veteran and medical director of Luxury Medical Group, licensed in all 50 states.")
PAGES["HormoneService.dc.html"] = ("hormone-support/", "Hormone Support With Peptides by Telehealth | Luxury Medical Group",
    "Peptide-based hormone support: growth hormone releasing peptides, kisspeptin and gonadorelin, with an optional $300 lab panel and weekly care team check-ins. Free consultation.")
CITY_PAGES = [("denver", "Denver"), ("colorado_springs", "Colorado Springs"), ("fort_collins", "Fort Collins"), ("aspen", "Aspen"), ("vail", "Vail"), ("castle_rock", "Castle Rock"), ("lone_tree", "Lone Tree"), ("parker", "Parker")]
for _slug, _name in CITY_PAGES:
    PAGES["City_%s.dc.html" % _slug] = ("locations/%s/" % _slug.replace("_", "-"),
        "Concierge Weight Loss & Peptide Therapy in %s, CO | Luxury Medical Group" % _name,
        "Luxury Medical Group team-guided weight loss, peptide therapy and recovery care for %s by telehealth, cold-shipped to your home. Based in Denver. Free consultation." % _name)
NOINDEX_ALWAYS = {"Calculator.dc.html"}
PAGES["PeptideLibrary.dc.html"] = ("peptide-library/", "Peptide Knowledge: Research & Evidence for 48 Peptides | Luxury Medical Group",
    "A guide to BPC-157, TB-500, GHK-Cu, NAD+, semaglutide, tirzepatide and more: what each is, how it works and what the research shows.")
_man = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "peptides", "manifest.json")
if os.path.exists(_man):
    for _m in json.load(open(_man)):
        PAGES[_m["file"]] = ("peptide-library/%s/" % _m["slug"], "%s: What It Is, How It Works & Research | LMG Peptide Knowledge" % _m["name"],
                             _m["desc"] if len(_m["desc"]) < 150 else _m["desc"][:147].rsplit(" ", 1)[0] + "...")


PEP_DIR = os.path.join(os.path.dirname(os.path.abspath(SRC)), "peptides")


def read(name):
    path = os.path.join(SRC, name)
    if not os.path.exists(path):
        path = os.path.join(PEP_DIR, name)
    with open(path, encoding="utf-8") as f:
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
    markup = re.sub(r'href="([A-Za-z0-9_]+\.dc\.html)(#[\w-]+)?"', repl, markup)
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
CO = [("Denver", "Our home base, served by telehealth"), ("Colorado Springs", "El Paso County"), ("Fort Collins", "Larimer County"), ("Aspen", "Pitkin County"), ("Vail", "Eagle County"), ("Castle Rock", "Douglas County"), ("Lone Tree", "Douglas County"), ("Parker", "Douglas County")]
PARTNER_TYPES = [
    ("Medical and family practices", "Add metabolic and longevity care without building it in-house."),
    ("Med spas", "Pair aesthetic services with Luxury Medical Group team-guided wellness."),
    ("Chiropractors and physical therapists", "Support recovery and body composition for your patients."),
    ("Red light and recovery studios", "Extend your recovery offering with clinical care."),
    ("Gyms, Pilates and private clubs", "Give members a trusted medical partner."),
    ("Corporate and first responder groups", "Wellness programs for teams and departments."),
]
ARTICLES = [
    ("Weight management", "Why exercise and diet are key to getting the most from your GLP-1", 7, "ExerciseArticle.dc.html"),
    ("Weight management", "Retatrutide: FDA approval status, results and when it may be available", 9, "RetatrutideArticle.dc.html"),
    ("Weight management", "How GLP-1 medicines work, explained by a physician", 6, None),
    ("Weight management", "What concierge weight loss costs, and what is included", 5, None),
    ("Healthy aging", "Which biomarkers matter most after 40", 7, None),
    ("Recovery", "Peptides and injury recovery: how they may support healing and what the research shows", 11, "PeptidesRecoveryArticle.dc.html"),
    ("Recovery", "Sleep, shift work and metabolism: what the research shows", 8, None),
    ("Peptides", "GLP-1s and peptides: what the research says about using them together", 8, "PeptidesArticle.dc.html"),
    ("First responders", "A wellness plan for 24-hour shifts", 6, None),
]
TOPICS = ["All", "Weight management", "Peptides", "Healthy aging", "Recovery", "First responders"]


def render_page(name, markup):
    if name == "Locations.dc.html":
        tpl = template_of(markup)
        markup = sc_for(markup, "\n".join(fill(tpl, "c", {"name": n, "line": l}).replace('href="#denver"', 'href="City_%s.dc.html"' % n.lower().replace(" ", "_")) for n, l in CO))
        tpl = template_of(markup)
        markup = sc_for(markup, "\n".join(fill(tpl, "s", s) for s in STATES))
    elif name == "Partners.dc.html":
        tpl = template_of(markup)
        markup = sc_for(markup, "\n".join(fill(tpl, "t", {"name": n, "line": l}) for n, l in PARTNER_TYPES))
        markup = markup.replace('<form style=', '<form data-demo-form style=').replace('<form data-meta-lead style=', '<form data-demo-form data-meta-lead style=')
    elif name == "Learn.dc.html":
        src_js = read("Learn.dc.html")
        TOPICS[:] = re.findall(r"'([^']+)'", re.search(r"const names = \[(.*?)\];", src_js).group(1))
        ARTICLES[:] = [(t, ti, int(r), h) for t, ti, r, h in re.findall(r"\{ topic: '([^']+)', title: '([^']+)', read: (\d+), href: '([^']+)' \}", src_js)]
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
        for field, val in (("mg", "10"), ("ml", "2"), ("dose", "0.25")):
            markup = markup.replace('value="{{%s}}" onChange="{{set%s}}"' % (field, field.capitalize()),
                                    'id="calc-%s" value="%s" step="any" min="0"' % (field, val))
        markup = markup.replace('<select value="{{scale}}" onChange="{{setScale}}"', '<select id="calc-scale"')
        markup = markup.replace('onClick="{{calc}}"', 'id="calc-go"').replace('onClick="{{reset}}"', 'id="calc-reset"')
        for out in ("conc", "vol", "units", "doses"):
            markup = markup.replace("{{%s}}" % out, '<span id="calc-%s">–</span>' % out)
    else:
        markup = markup.replace('<form style=', '<form data-demo-form style=').replace('<form data-meta-lead style=', '<form data-demo-form data-meta-lead style=')
    if name == "Main.dc.html":
        markup = markup.replace('<form style=', '<form data-demo-form style=').replace('<form data-meta-lead style=', '<form data-demo-form data-meta-lead style=')
    if "{{" in markup:
        raise SystemExit("Unrendered template value left in %s" % name)
    return markup


def tag_cards(markup):
    """Give bordered/padded content cards the premium card treatment; mark the featured plan."""
    def tag(m):
        t = m.group(0)
        sm = re.search(r'style="([^"]*)"', t)
        st = sm.group(1) if sm else ""
        if "class=" in t or "border-radius: 999px" in st or not re.search(r"padding: (2[4-9]|3\d)px", st):
            return t
        featured = "border: 1px solid #C9A45C; background: #121211" in st
        bordered = "border: 1px solid #2A2722" in st
        filled = re.search(r"background: #(0B0B0C|121211); padding: (2[4-9]|3\d)px", st)
        if not (featured or bordered or filled):
            return t
        cls = "lux-card featured" if featured else "lux-card"
        return t.replace("<" + m.group(1) + " ", '<%s class="%s" ' % (m.group(1), cls), 1)
    return re.sub(r"<(div|a|article|aside|form)\b[^>]*>", tag, markup)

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
    "areaServed": [{"@type": "Country", "name": "United States"}, {"@type": "Place", "name": "International, where legally permitted"}],
    "medicalSpecialty": ["Obesity medicine", "Preventive medicine"],
    "founder": [{"@type": "Person", "name": "Chandler Phillips", "jobTitle": "Co-founder, Certified Peptide Specialist"}, {"@type": "Person", "name": "Nicole Reinhardt", "jobTitle": "Co-founder, Certified Peptide Specialist"}],
    "sameAs": ["https://g.page/r/CUpdCh8K7G3tEAE"],
}
PHYSICIAN = {"@type": "Physician", "@id": SITE + "/about/dr-james-hill/#dr-hill", "name": "Dr. James O. Hill II, DO",
             "url": SITE + "/about/dr-james-hill/", "image": SITE + "/assets/img/dr-hill.jpg",
             "medicalSpecialty": "Emergency", "jobTitle": "Medical director",
             "alumniOf": {"@type": "CollegeOrUniversity", "name": "Nova Southeastern University College of Osteopathic Medicine"},
             "worksFor": {"@id": SITE + "/#org"}}


def schema_for(name, path, title, desc, markup):
    url = SITE + "/" + path
    graph = []
    if name == "Main.dc.html":
        graph += [ORG, PHYSICIAN]
    elif name == "About.dc.html":
        graph += [ORG, PHYSICIAN]
    elif name == "DrHill.dc.html":
        graph += [ORG, PHYSICIAN, {"@type": "ProfilePage", "url": url, "name": title, "mainEntity": {"@id": PHYSICIAN["@id"]}, "dateModified": "2026-12-16"}]
    elif name in ("SafetyArticle.dc.html", "EditorialArticle.dc.html"):
        graph.append({"@type": "MedicalWebPage", "headline": title, "url": url, "description": desc, "dateModified": "2026-12-16",
                      "author": {"@type": "Organization", "name": "Luxury Medical Group editorial team"}, "publisher": {"@id": ORG["@id"]}})
    elif name.startswith("Pep_"):
        graph.append({"@type": "MedicalWebPage", "headline": title, "url": url, "description": desc, "dateModified": "2026-12-14",
                      "about": {"@type": "Drug", "name": re.sub(r":.*", "", title)},
                      "author": {"@type": "Organization", "name": "Luxury Medical Group editorial team"}, "publisher": {"@id": ORG["@id"]}})
    elif name.endswith("Article.dc.html"):
        about = {"RetatrutideArticle.dc.html": {"@type": "Drug", "name": "Retatrutide"},
                 "PeptidesArticle.dc.html": {"@type": "MedicalTherapy", "name": "GLP-1 and peptide combination therapy"},
                 "ExerciseArticle.dc.html": {"@type": "MedicalTherapy", "name": "Exercise and nutrition during GLP-1 treatment"},
                 "PeptidesRecoveryArticle.dc.html": {"@type": "MedicalTherapy", "name": "Peptides in soft-tissue injury recovery"}}.get(name, {"@type": "Thing", "name": re.sub(r"\s*[|:(].*", "", title)})
        graph.append({"@type": "MedicalWebPage", "headline": title, "url": url, "description": desc,
                      "dateModified": "2026-12-14", "about": about,
                      "author": {"@type": "Organization", "name": "Luxury Medical Group editorial team", "url": SITE + "/learn/"}, "publisher": {"@id": ORG["@id"]}})
    elif name.startswith("City_"):
        city = re.search(r" in (.*?), CO", title).group(1)
        graph.append({"@type": "Service", "name": "Concierge weight loss and peptide therapy in %s, Colorado" % city, "provider": {"@id": ORG["@id"]},
                      "areaServed": {"@type": "City", "name": city, "containedInPlace": {"@type": "State", "name": "Colorado"}},
                      "availableChannel": {"@type": "ServiceChannel", "name": "Telehealth"}, "url": url})
    elif name in ("HormoneService.dc.html", "WeightManagement.dc.html", "Memberships.dc.html", "Partners.dc.html", "FirstResponders.dc.html", "RecoveryService.dc.html", "PerformanceService.dc.html"):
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
        if path.startswith("locations/") and path != "locations/":
            crumbs.append(("Locations", SITE + "/locations/"))
        if path.startswith("peptide-library/") and path != "peptide-library/":
            crumbs.append(("Peptide knowledge", SITE + "/peptide-library/"))
        crumbs.append((re.sub(r"\s*[|:].*", "", title), url))
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]})
    faq = faq_schema(markup)
    if faq:
        graph.append(faq)
    return {"@context": "https://schema.org", "@graph": graph}


SCRIPT = """<script>

(function(){
var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('[data-fx]').forEach(function(sec){
 var ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');
 svg.setAttribute('class','fx fx-veins');svg.setAttribute('viewBox','0 0 1200 800');svg.setAttribute('preserveAspectRatio','none');svg.setAttribute('aria-hidden','true');
 svg.innerHTML='<defs><linearGradient id="vg" x1="0" x2="1"><stop offset="0" stop-color="#8b6b2f" stop-opacity="0"/><stop offset=".5" stop-color="#f3dfa6"/><stop offset="1" stop-color="#8b6b2f" stop-opacity="0"/></linearGradient></defs>'+
  [['M-40 640 C160 540 280 660 440 520 S720 400 880 440 S1100 280 1260 320',1.3,13],
   ['M-40 190 C130 250 310 130 470 230 S650 340 830 260 S1050 130 1260 170',0.7,24],
   ['M-40 420 C200 360 340 470 520 390 S800 250 960 330 S1140 420 1260 380',0.9,18],
   ['M-40 760 C220 700 380 780 600 690 S900 600 1260 660',0.6,28],
   ['M200 -40 C260 160 180 300 300 460 S420 720 380 860',0.5,22],
   ['M900 -40 C860 140 960 280 900 420 S820 680 940 860',0.6,26]].map(function(p){return '<path d="'+p[0]+'" stroke-width="'+p[1]+'" style="animation-duration:'+p[2]+'s"/>';}).join('');
 sec.insertBefore(svg,sec.firstChild);
 var c=document.createElement('canvas');c.className='fx';c.setAttribute('aria-hidden','true');sec.insertBefore(c,sec.firstChild);
 var ctx=c.getContext('2d'),dpr=Math.min(window.devicePixelRatio||1,2),W=0,H=0,parts=[],vis=true;
 function size(){var r=sec.getBoundingClientRect();W=r.width;H=r.height;c.width=W*dpr;c.height=H*dpr;ctx.setTransform(dpr,0,0,dpr,0,0);}
 function seed(){parts=[];var n=Math.round(Math.min(90,W*H/14000));for(var i=0;i<n;i++)parts.push({x:Math.random()*W,y:Math.random()*H,r:Math.random()*1.6+.3,vy:-(Math.random()*.25+.05),vx:(Math.random()-.5)*.12,a:Math.random()*Math.PI*2,s:Math.random()*.02+.005});}
 function draw(){ctx.clearRect(0,0,W,H);for(var i=0;i<parts.length;i++){var p=parts[i];p.x+=p.vx;p.y+=p.vy;p.a+=p.s;if(p.y<-5){p.y=H+5;p.x=Math.random()*W;}
  var al=.25+.55*(0.5+0.5*Math.sin(p.a));var g=ctx.createRadialGradient(p.x,p.y,0,p.x,p.y,p.r*4);g.addColorStop(0,'rgba(243,223,166,'+al+')');g.addColorStop(1,'rgba(201,164,92,0)');ctx.fillStyle=g;ctx.beginPath();ctx.arc(p.x,p.y,p.r*4,0,Math.PI*2);ctx.fill();}
  if(vis&&!reduce)requestAnimationFrame(draw);}
 size();seed();draw();
 window.addEventListener('resize',function(){size();seed();if(reduce)draw();});
 if('IntersectionObserver' in window){new IntersectionObserver(function(e){var was=vis;vis=e[0].isIntersecting;if(vis&&!was&&!reduce)requestAnimationFrame(draw);}).observe(sec);}
});
if(!reduce&&'IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{threshold:.12});
 document.querySelectorAll('section:not([data-fx]),article > h2').forEach(function(el){el.classList.add('reveal');io.observe(el);});}
})();

(function(){var h=document.querySelector('header');if(!h)return;var nav=h.querySelector('nav[aria-label="Main"]');var cta=h.querySelector('a[style*="linear-gradient(120deg"]');if(!nav||!cta)return;
 var b=document.createElement('button');b.type='button';b.className='menu-btn';b.setAttribute('aria-label','Open menu');b.setAttribute('aria-expanded','false');
 b.innerHTML='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>';
 cta.parentElement.appendChild(b);b.addEventListener('click',function(){var o=h.classList.toggle('menu-open');b.setAttribute('aria-expanded',o?'true':'false');b.setAttribute('aria-label',o?'Close menu':'Open menu');});})();

(function(){
var bar=document.createElement('div');bar.className='progress';document.body.appendChild(bar);
function prog(){var h=document.documentElement;var m=h.scrollHeight-h.clientHeight;bar.style.width=(m>0?(h.scrollTop/m*100):0)+'%';}
window.addEventListener('scroll',prog,{passive:true});prog();
document.querySelectorAll('.lux-card').forEach(function(c){c.addEventListener('mousemove',function(e){var r=c.getBoundingClientRect();c.style.setProperty('--mx',(e.clientX-r.left)+'px');c.style.setProperty('--my',(e.clientY-r.top)+'px');});});
var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
var nums=document.querySelectorAll('[data-count]');
function run(el){var t=el.getAttribute('data-count');if(t===''||reduce)return;var target=parseFloat(t),pre=el.getAttribute('data-prefix')||'',suf=el.getAttribute('data-suffix')||'',st=null;
 function step(ts){if(!st)st=ts;var k=Math.min(1,(ts-st)/1600);var e=1-Math.pow(1-k,3);el.textContent=pre+Math.round(target*e)+suf;if(k<1)requestAnimationFrame(step);}requestAnimationFrame(step);}
if('IntersectionObserver' in window){var io2=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){run(e.target);io2.unobserve(e.target);}});},{threshold:.6});nums.forEach(function(n){io2.observe(n);});}
})();
(function(){var vs=document.querySelectorAll('video[data-lazy-autoplay]');if(!vs.length)return;if(!('IntersectionObserver' in window)){vs.forEach(function(v){v.preload='auto';var p=v.play();if(p&&p.catch)p.catch(function(){});});return;}
var io=new IntersectionObserver(function(es){es.forEach(function(e){var v=e.target;if(e.isIntersecting){if(v.preload!=='auto')v.preload='auto';var p=v.play();if(p&&p.catch)p.catch(function(){});}else if(!v.paused&&v.muted){v.pause();}});},{rootMargin:'200px 0px'});vs.forEach(function(v){io.observe(v);});})();
document.querySelectorAll('video[autoplay]').forEach(function(v){v.muted=true;var p=v.play();if(p&&p.catch){p.catch(function(){});}});
document.querySelectorAll('form[data-endpoint]').forEach(function(f){f.addEventListener('submit',function(e){e.preventDefault();var b=f.querySelector('button[type=submit]');if(!b||b.disabled)return;var t=b.textContent;b.disabled=true;b.textContent='Sending...';
 var old=f.querySelector('[data-form-msg]');if(old)old.remove();
 function msg(txt,ok){var m=document.createElement('p');m.setAttribute('data-form-msg','');m.setAttribute('role','status');m.style.cssText='grid-column:1/-1;flex-basis:100%;margin:0;font-size:15px;color:'+(ok?'#C9A45C':'#E8A0A0');m.textContent=txt;f.appendChild(m);}
 fetch(f.getAttribute('data-endpoint'),{method:'POST',body:new FormData(f),headers:{'Accept':'application/json'}}).then(function(r){if(!r.ok)throw new Error(r.status);
  msg(f.getAttribute('data-success')||'Thank you. We received your message.',true);f.dispatchEvent(new CustomEvent('lmg:form-success',{bubbles:true}));f.reset();b.textContent='Sent';})
 .catch(function(){b.disabled=false;b.textContent=t;msg('Something went wrong. Please call or text (720) 615-8162 and our team will help right away.',false);});});});
document.querySelectorAll('form[data-demo-form]').forEach(function(f){f.addEventListener('submit',function(e){e.preventDefault();});
 f.querySelectorAll('button').forEach(function(b){b.addEventListener('click',function(){b.textContent='Preview only: connect this form to your booking system';});});});
var btns=document.querySelectorAll('.topic-btn');
btns.forEach(function(b){b.addEventListener('click',function(){var t=b.getAttribute('data-topic');
 btns.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false');});
 document.querySelectorAll('a[data-topic]').forEach(function(c){c.style.display=(t==='All'||c.getAttribute('data-topic')===t)?'':'none';});});});
var mg=document.getElementById('calc-mg');
if(mg){var ml=document.getElementById('calc-ml'),dose=document.getElementById('calc-dose'),sc=document.getElementById('calc-scale');
 function calc(){var a=parseFloat(mg.value),b=parseFloat(ml.value),c=parseFloat(dose.value),u=parseFloat(sc.value),ok=a>0&&b>0&&c>0;
  var conc=ok?a/b:0,vol=ok?c/conc:0;
  document.getElementById('calc-conc').textContent=ok?conc.toFixed(3)+' mg/mL':'—';
  document.getElementById('calc-vol').textContent=ok?vol.toFixed(3)+' mL':'—';
  document.getElementById('calc-units').textContent=ok?(vol*u).toFixed(1)+' units/marks':'—';
  document.getElementById('calc-doses').textContent=ok?(a/c).toFixed(1)+' doses':'—';}
 [mg,ml,dose,sc].forEach(function(i){i.addEventListener('input',calc);i.addEventListener('change',calc);});
 document.getElementById('calc-go').addEventListener('click',calc);
 document.getElementById('calc-reset').addEventListener('click',function(){mg.value='10';ml.value='2';dose.value='0.25';sc.value='100';calc();});
 calc();}
(function(){var root=document.querySelector('[data-quiz]');if(!root)return;
var L={};document.querySelectorAll('[data-quiz-link]').forEach(function(a){L[a.getAttribute('data-quiz-link')]=a.getAttribute('href');});
var GOALS=[['weight','Lose weight'],['recovery','Recover from an injury'],['performance','Performance, energy and strength'],['aging','Healthy aging and longevity'],['hormone','Hormone support']];
var A={goal:null,extras:[],ft:'',inch:'',lbs:'',cond:null,safety:[],who:null,where:null};var step=0;
function esc(t){return String(t).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function steps(){var s=['goal','extras'];if(A.goal==='weight'||A.extras.indexOf('weight')>-1)s.push('body');s.push('safety','who','where');return s;}
var BTN='text-align:left;background:#0B0B0C;color:#F5F3EE;border:1px solid #3A362F;border-radius:14px;padding:16px 18px;font-family:Jost,system-ui,sans-serif;font-size:16px;cursor:pointer;width:100%';
var ON='text-align:left;background:rgba(201,164,92,.14);color:#F5F3EE;border:1px solid #C9A45C;border-radius:14px;padding:16px 18px;font-family:Jost,system-ui,sans-serif;font-size:16px;cursor:pointer;width:100%';
var GOLD='background:linear-gradient(120deg,#8B6B2F,#C9A45C 38%,#F3DFA6 52%,#C9A45C 66%,#8B6B2F);color:#140F04;border:0;border-radius:999px;font-family:Jost,system-ui,sans-serif;font-size:14px;font-weight:600;padding:14px 26px;cursor:pointer;text-decoration:none;display:inline-block;text-transform:uppercase;letter-spacing:.1em';
var GHOST='background:transparent;color:#F5F3EE;border:1px solid #3A362F;border-radius:999px;font-family:Jost,system-ui,sans-serif;font-size:14px;padding:13px 24px;cursor:pointer;text-decoration:none;display:inline-block';
var INP='background:#0B0B0C;border:1px solid #3A362F;border-radius:14px;color:#F5F3EE;padding:14px;font-size:16px;width:100%;box-sizing:border-box;font-family:inherit';
function head(n,total,q,sub){return '<div style="display:flex;justify-content:space-between;font-size:13px;color:#A8A49C"><span>Question '+n+' of '+total+'</span><span>About 2 minutes</span></div><div style="height:4px;background:#2A2722;border-radius:999px"><div style="width:'+Math.round(n/total*100)+'%;height:4px;background:#C9A45C;border-radius:999px;transition:width .3s"></div></div><h2 style="margin:0;font-family:Cinzel,Georgia,serif;font-weight:500;font-size:26px">'+q+'</h2>'+(sub?'<p style="margin:0;color:#A8A49C;font-size:14px">'+sub+'</p>':'');}
function opts(list,sel,multi){return '<div style="display:flex;flex-direction:column;gap:10px">'+list.map(function(o){var on=multi?sel.indexOf(o[0])>-1:sel===o[0];return '<button type="button" data-v="'+o[0]+'" aria-pressed="'+on+'" style="'+(on?ON:BTN)+'">'+(multi?(on?'✓ ':'')+'':'')+esc(o[1])+'</button>';}).join('')+'</div>';}
function nav(canNext,last){return '<div style="display:flex;flex-wrap:wrap;gap:12px;justify-content:space-between;align-items:center;padding-top:4px">'+(step>0?'<button type="button" data-back style="'+GHOST+'">Back</button>':'<span></span>')+'<button type="button" data-next style="'+GOLD+(canNext?'':';opacity:.45;cursor:not-allowed')+'"'+(canNext?'':' disabled')+'>'+(last?'See my match':'Next')+'</button></div>';}
function bmi(){var h=(parseFloat(A.ft)||0)*12+(parseFloat(A.inch)||0),w=parseFloat(A.lbs);return h>0&&w>0?703*w/(h*h):null;}
function render(){var S=steps(),k=S[step],n=step+1,t=S.length,last=step===t-1,h='';
 if(k==='goal'){h=head(n,t,'What is your main goal?')+opts(GOALS,A.goal,false)+nav(!!A.goal,last);}
 else if(k==='extras'){h=head(n,t,'Anything else you would like help with?','Choose any that apply, or skip.')+opts(GOALS.filter(function(g){return g[0]!==A.goal;}),A.extras,true)+nav(true,last);}
 else if(k==='body'){var b=bmi();h=head(n,t,'Your height and weight','Used to estimate your BMI, one of the factors providers consider for GLP-1 programs.')+
  '<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px"><label style="display:flex;flex-direction:column;gap:6px;font-size:13px;color:#A8A49C">Feet<input data-f="ft" type="number" min="3" max="8" value="'+esc(A.ft)+'" style="'+INP+'"></label><label style="display:flex;flex-direction:column;gap:6px;font-size:13px;color:#A8A49C">Inches<input data-f="inch" type="number" min="0" max="11" value="'+esc(A.inch)+'" style="'+INP+'"></label><label style="display:flex;flex-direction:column;gap:6px;font-size:13px;color:#A8A49C">Weight (lbs)<input data-f="lbs" type="number" min="60" max="700" value="'+esc(A.lbs)+'" style="'+INP+'"></label></div>'+
  '<div data-bmi style="font-size:15px;color:#D9D5CC">'+(b?'Estimated BMI: <strong style="color:#C9A45C">'+b.toFixed(1)+'</strong>':'')+'</div>'+
  '<p style="margin:0;font-size:15px;color:#F5F3EE">Do you have high blood pressure, prediabetes or type 2 diabetes, high cholesterol or sleep apnea?</p>'+opts([['yes','Yes'],['no','No'],['unsure','Not sure']],A.cond,false)+nav(!!b&&!!A.cond,last);}
 else if(k==='safety'){h=head(n,t,'Do any of these apply to you?','Choose any that apply. This helps your provider prepare, and it does not rule you out.')+opts([['preg','Pregnant, breastfeeding or planning a pregnancy'],['mtc','Personal or family history of medullary thyroid cancer or MEN2'],['panc','History of pancreatitis'],['t1d','Type 1 diabetes'],['none','None of these']],A.safety,true)+nav(A.safety.length>0,last);}
 else if(k==='who'){h=head(n,t,'Do you serve or have you served?','Eligible first responders and veterans receive 20% off memberships.')+opts([['fr','Police, fire, EMS, dispatch or corrections'],['vet','Military veteran'],['no','Neither']],A.who,false)+nav(!!A.who,last);}
 else if(k==='where'){h=head(n,t,'Where do you live?')+opts([['co','Colorado'],['us','Another U.S. state'],['intl','Outside the United States']],A.where,false)+nav(!!A.where,last);}
 root.innerHTML=h;wire(k);}
function wire(k){root.querySelectorAll('[data-v]').forEach(function(b){b.addEventListener('click',function(){var v=b.getAttribute('data-v');
  if(k==='goal'){A.goal=v;A.extras=A.extras.filter(function(x){return x!==v;});}
  else if(k==='extras'){var i=A.extras.indexOf(v);if(i>-1)A.extras.splice(i,1);else A.extras.push(v);}
  else if(k==='body')A.cond=v;
  else if(k==='safety'){if(v==='none')A.safety=A.safety.indexOf('none')>-1?[]:['none'];else{A.safety=A.safety.filter(function(x){return x!=='none';});var j=A.safety.indexOf(v);if(j>-1)A.safety.splice(j,1);else A.safety.push(v);}}
  else if(k==='who')A.who=v;else if(k==='where')A.where=v;render();});});
 root.querySelectorAll('[data-f]').forEach(function(i){i.addEventListener('input',function(){A[i.getAttribute('data-f')]=i.value;var b=bmi(),out=root.querySelector('[data-bmi]');out.innerHTML=b?'Estimated BMI: <strong style="color:#C9A45C">'+b.toFixed(1)+'</strong>':'';var nx=root.querySelector('[data-next]');var ok=!!b&&!!A.cond;nx.disabled=!ok;nx.style.opacity=ok?'1':'.45';nx.style.cursor=ok?'pointer':'not-allowed';});});
 var bk=root.querySelector('[data-back]');if(bk)bk.addEventListener('click',function(){step--;render();});
 var nx=root.querySelector('[data-next]');if(nx)nx.addEventListener('click',function(){if(nx.disabled)return;if(step===steps().length-1)result();else{step++;render();}root.scrollIntoView({behavior:'smooth',block:'start'});});}
function result(){var wantsW=A.goal==='weight'||A.extras.indexOf('weight')>-1,b=bmi(),glp=wantsW&&b&&(b>=30||(b>=27&&A.cond!=='no'));
 var others=[A.goal].concat(A.extras).filter(function(x){return x!=='weight';}).length;var prog,link,plan,price;
 var PROG={weight:['Medical weight management','weight'],recovery:['Injury recovery','recovery'],performance:['Performance optimization','performance'],aging:['Longevity and healthy aging','peptides'],hormone:['Hormone support','hormone']};
 var PLANS={'Triple Stack':{p:499,s:'3 peptides, no GLP-1',i:['3 specialist-selected peptides','No GLP-1 medicine included']},'Quad Stack':{p:699,s:'4 peptides, no GLP-1',i:['4 specialist-selected peptides','No GLP-1 medicine included']},'Silver':{p:699,s:'GLP-1 + 2 supporting peptides',i:['1 GLP-1 program (semaglutide or tirzepatide), if eligible','2 specialist-selected supporting peptides']},'Gold':{p:799,s:'GLP-1 + 3 supporting peptides',i:['1 GLP-1 program (semaglutide or tirzepatide), if eligible','3 specialist-selected supporting peptides','Priority concierge support']},'Platinum':{p:999,s:'GLP-1 + 4 supporting peptides',i:['1 GLP-1 program (semaglutide or tirzepatide), if eligible','4 specialist-selected supporting peptides','Priority concierge support']}};
 var ALL=['Free consultation and team evaluation','Weekly care team check-ins','Direct access to your care team 7 days a week','Cold-shipped to your door'];
 if(wantsW&&glp){prog=PROG.weight;var ex=[A.goal].concat(A.extras).filter(function(x){return x!=='weight';}).length;
  if(ex>=2){plan='Platinum';price=999;}else if(ex===1){plan='Gold';price=799;}else{plan='Silver';price=699;}}
 else{prog=PROG[A.goal==='weight'?(A.extras.filter(function(x){return x!=='weight';})[0]||'weight'):A.goal];if(others>=2){plan='Quad Stack';price=699;}else{plan='Triple Stack';price=499;}}
 var disc=A.who==='fr'||A.who==='vet';var notes=[];
 if(wantsW&&!glp)notes.push('Based on your BMI, a GLP-1 program may not be the first step. Your provider can review other options for your goals during your consultation.');
 if(wantsW&&glp)notes.push('Your BMI'+(b?' ('+b.toFixed(1)+')':'')+' is in a range where providers commonly consider GLP-1 programs. Final eligibility is confirmed after your evaluation.');
 if(A.safety.length&&A.safety.indexOf('none')<0)notes.push('You noted a health history item that your provider will review. Some medicines may not be right for you, and your provider will tailor the plan to keep you safe.');
 if(A.where==='intl')notes.push('For clients outside the U.S., our team confirms what we can offer in your country before you begin.');
 if(A.where==='co')notes.push('We are based in Denver and care for patients across Colorado by telehealth.');
 var pr=disc?'<span style="text-decoration:line-through;color:#8E8A82;font-size:20px;margin-right:10px">$'+price+'</span>$'+Math.round(price*.8):'$'+price;
 root.innerHTML='<span style="color:#C9A45C;font-size:12px;letter-spacing:.24em;text-transform:uppercase">Your match</span>'+
 '<h2 style="margin:0;font-family:Cinzel,Georgia,serif;font-weight:500;font-size:32px">'+prog[0]+'</h2>'+
 '<div style="display:flex;flex-wrap:wrap;gap:16px;align-items:stretch">'+
 '<div style="flex:1 1 260px;border:1px solid #2A2722;border-radius:16px;background:radial-gradient(circle at top left,rgba(201,164,92,.14),#0B0B0C);padding:20px;display:flex;flex-direction:column;gap:6px"><span style="font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#A8A49C">Suggested membership</span><span style="font-family:Cinzel,Georgia,serif;font-size:26px">'+plan+'</span><span style="font-size:30px;font-family:Cinzel,Georgia,serif;color:#C9A45C">'+pr+'<span style="font-family:Jost,system-ui,sans-serif;font-size:14px;color:#A8A49C"> /month</span></span>'+(disc?'<span style="font-size:13px;color:#D9D5CC">Includes your 20% '+(A.who==='fr'?'first responder':'veteran')+' discount</span>':'')+'<span style="font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#C9A45C;margin-top:10px">What is included</span>'+'<ul style="margin:0;padding-left:18px;display:flex;flex-direction:column;gap:4px;font-size:14px;color:#D9D5CC">'+PLANS[plan].i.concat(ALL).map(function(x){return '<li>'+x+'</li>';}).join('')+'</ul>'+'<span style="font-size:13px;color:#A8A49C;margin-top:4px">Optional lab panel: $300 one-time. No startup fees, cancel anytime.</span></div>'+
 '<div style="flex:1 1 260px;display:flex;flex-direction:column;gap:10px;font-size:15px;color:#D9D5CC">'+notes.map(function(x){return '<p style="margin:0">'+x+'</p>';}).join('')+'</div></div>'+
 '<div style="display:flex;flex-direction:column;gap:10px"><span style="font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#A8A49C">All memberships at a glance</span>'+'<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(118px,1fr));gap:10px">'+Object.keys(PLANS).map(function(k){var on=k===plan;return '<div style="border:1px solid '+(on?'#C9A45C':'#2A2722')+';border-radius:12px;padding:12px;background:'+(on?'rgba(201,164,92,.1)':'#0B0B0C')+';display:flex;flex-direction:column;gap:4px"><span style="font-family:Cinzel,Georgia,serif;font-size:16px">'+k+'</span>'+(on?'<span style="font-size:11px;color:#C9A45C;letter-spacing:.08em;text-transform:uppercase">Your match</span>':(k==='Platinum'?'<span style="font-size:11px;color:#A8A49C;letter-spacing:.08em;text-transform:uppercase">Most chosen</span>':''))+'<span style="color:#C9A45C;font-size:15px">$'+PLANS[k].p+'/mo</span><span style="font-size:13px;color:#D9D5CC">'+PLANS[k].s+'</span></div>';}).join('')+'</div></div>'+
 '<div style="display:flex;flex-wrap:wrap;gap:12px;padding-top:6px"><a href="'+L.book+'" style="'+GOLD+'">Book your free consultation</a><a href="'+L[prog[1]]+'" style="'+GHOST+'">Learn about '+prog[0].toLowerCase()+'</a><a href="'+L.memberships+'" style="'+GHOST+'">Compare memberships</a>'+(disc?'<a href="'+L.responders+'" style="'+GHOST+'">First responder program</a>':'')+'</div>'+
 '<button type="button" data-restart style="align-self:flex-start;background:none;border:0;color:#A8A49C;text-decoration:underline;cursor:pointer;font-family:inherit;font-size:14px;padding:0">Start over</button>';
 root.querySelector('[data-restart]').addEventListener('click',function(){A={goal:null,extras:[],ft:'',inch:'',lbs:'',cond:null,safety:[],who:null,where:null};step=0;render();});}
render();})();
(function(){var h=document.querySelector('header');if(!h)return;var b=h.querySelector('a[style*="linear-gradient(120deg"]');var q=document.querySelector('footer a[href*="eligibility-quiz"]');if(!b||!q)return;
var bar=document.createElement('div');bar.className='mbar';bar.innerHTML='<a class="mbar-q" href="'+q.getAttribute('href')+'">Take the quiz</a><a class="mbar-b" href="'+b.getAttribute('href')+'">Free consultation</a>';document.body.appendChild(bar);})();
</script>"""

CSS = """
/* ---- Mobile sticky call-to-action bar ---- */
.mbar{display:none}
@media (max-width:900px){.mbar{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:60;gap:10px;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:rgba(11,11,12,.94);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-top:1px solid rgba(201,164,92,.35)}
.mbar a{flex:1;text-align:center;border-radius:999px;font-family:Jost,system-ui,sans-serif;font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;text-decoration:none;padding:13px 8px}
.mbar-q{border:1px solid #C9A45C;color:#F5F3EE}.mbar-b{background:linear-gradient(120deg,#8B6B2F,#C9A45C 38%,#F3DFA6 52%,#C9A45C 66%,#8B6B2F);color:#140F04}
body{padding-bottom:72px}}

/* ---- Live-site polish: gold veins, particles, sheen, glass header, reveals ---- */
@keyframes sheen{0%{background-position:0% 50%}100%{background-position:200% 50%}}
@keyframes vein{0%{stroke-dashoffset:1600}50%{stroke-dashoffset:0}100%{stroke-dashoffset:-1600}}
span[style*="background-clip: text"]{background-size:200% auto!important;animation:sheen 7s linear infinite}
header{position:sticky;top:0;z-index:50;background:rgba(11,11,12,.82)!important;backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border-bottom:1px solid rgba(201,164,92,.22)!important}
[data-fx]{position:relative;overflow:hidden;isolation:isolate}
[data-fx]>*:not(.fx){position:relative;z-index:1}
.fx{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:0}
.fx-veins{opacity:.6}
.fx-veins path{fill:none;stroke:url(#vg);stroke-dasharray:1600;animation:vein linear infinite}
a[style*="linear-gradient(120deg"],button[style*="linear-gradient(120deg"]{background-size:200% auto!important;transition:background-position .6s ease,box-shadow .3s ease,transform .3s ease;box-shadow:0 8px 24px rgba(201,164,92,.18)}
a[style*="linear-gradient(120deg"]:hover,button[style*="linear-gradient(120deg"]:hover{background-position:100% 50%!important;box-shadow:0 12px 34px rgba(201,164,92,.35);transform:translateY(-1px)}
a[style*="border-radius: 999px"][style*="rgba(5,5,5,0.4)"]{transition:background .3s ease,box-shadow .3s ease}
a[style*="border-radius: 999px"][style*="rgba(5,5,5,0.4)"]:hover{background:rgba(201,164,92,.12)!important;box-shadow:0 0 0 4px rgba(201,164,92,.08)}
a[style*="padding: 32px"],a[style*="padding: 28px"]{transition:box-shadow .35s ease,transform .35s ease}
a[style*="padding: 32px"]:hover,a[style*="padding: 28px"]:hover{box-shadow:inset 0 0 0 1px #C9A45C,0 18px 40px rgba(0,0,0,.45);transform:translateY(-2px)}
img[src*="assets/img/"]{box-shadow:0 0 0 6px rgba(201,164,92,.06),0 30px 70px rgba(0,0,0,.6)}
.reveal{opacity:0;transform:translateY(24px);transition:opacity .9s ease,transform .9s ease}
.reveal.in{opacity:1;transform:none}

.menu-btn{display:none;width:44px;height:44px;border-radius:50%;border:1px solid rgba(201,164,92,.6);background:rgba(5,5,5,.4);color:#F5F3EE;cursor:pointer;align-items:center;justify-content:center}
@media (max-width:1320px){
 header nav[aria-label="Main"]{display:none!important;width:100%;flex-direction:column;gap:0!important;padding:8px 0 4px}
 header.menu-open nav[aria-label="Main"]{display:flex!important}
 header nav[aria-label="Main"] a{padding:12px 0!important;border-top:1px solid rgba(201,164,92,.15)}
 .menu-btn{display:inline-flex}
 header a[style*="linear-gradient(120deg"]{padding:11px 16px!important;font-size:11px!important}
 header img[alt=""]{height:44px!important}header img[alt="Luxury Medical Group"]{height:30px!important}
}

/* ---- Premium layer ---- */
html{scroll-behavior:smooth}
::selection{background:#C9A45C;color:#0B0B0C}
html{scrollbar-color:#8B6B2F #0B0B0C;scrollbar-width:thin}
body::after{content:"";position:fixed;inset:0;pointer-events:none;z-index:200;opacity:.05;mix-blend-mode:overlay;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
.progress{position:fixed;top:0;left:0;height:2px;width:0;z-index:300;background:linear-gradient(90deg,#8B6B2F,#F3DFA6,#C9A45C);box-shadow:0 0 12px rgba(243,223,166,.6)}
section[style*="border-top: 1px solid #2A2722"],section[style*="border-bottom: 1px solid #2A2722"]{border-image:linear-gradient(90deg,transparent,rgba(201,164,92,.45),transparent) 1!important}
footer{position:relative;border-top:none!important}
footer::before{content:"";position:absolute;top:0;left:0;right:0;height:1px;background:linear-gradient(90deg,transparent,rgba(243,223,166,.7),transparent)}
span[style*="letter-spacing: 0.24em"]::before{content:"";display:inline-block;width:28px;height:1px;margin-right:12px;vertical-align:middle;background:linear-gradient(90deg,transparent,#C9A45C)}
.lux-card{position:relative;background:linear-gradient(160deg,#181715 0%,#0E0E0D 60%)!important;transition:transform .45s cubic-bezier(.2,.7,.2,1),box-shadow .45s ease!important;overflow:hidden}
.lux-card::before{content:"";position:absolute;inset:0;padding:1px;background:linear-gradient(140deg,rgba(243,223,166,.55),rgba(201,164,92,.06) 35%,rgba(201,164,92,.06) 65%,rgba(243,223,166,.4));-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;pointer-events:none;border-radius:inherit}
.lux-card::after{content:"";position:absolute;inset:0;pointer-events:none;opacity:0;transition:opacity .4s ease;background:radial-gradient(420px circle at var(--mx,50%) var(--my,0%),rgba(243,223,166,.12),transparent 60%)}
.lux-card:hover{transform:translateY(-4px);box-shadow:0 24px 60px rgba(0,0,0,.55),0 0 0 1px rgba(201,164,92,.35)!important}
.lux-card:hover::after{opacity:1}
.lux-card>*{position:relative;z-index:1}
@keyframes glowpulse{0%,100%{box-shadow:0 0 0 1px rgba(201,164,92,.6),0 0 40px rgba(201,164,92,.10)}50%{box-shadow:0 0 0 1px rgba(243,223,166,.9),0 0 70px rgba(201,164,92,.25)}}
.featured{animation:glowpulse 4.5s ease-in-out infinite}
section[style*="background: #C9A45C"]{background:linear-gradient(110deg,#8B6B2F,#C9A45C 28%,#F3DFA6 50%,#C9A45C 72%,#8B6B2F)!important;background-size:220% auto!important;animation:sheen 12s linear infinite}
section[style*="background: #C9A45C"] h2{color:#140F04}
@keyframes rise{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
[data-fx]>div>*{animation:rise .9s cubic-bezier(.2,.7,.2,1) both}
[data-fx]>div>*:nth-child(2){animation-delay:.12s}[data-fx]>div>*:nth-child(3){animation-delay:.24s}[data-fx]>div>*:nth-child(4){animation-delay:.36s}[data-fx]>div>*:nth-child(5){animation-delay:.48s}[data-fx]>div>*:nth-child(6){animation-delay:.6s}
[data-count]{background:linear-gradient(100deg,#8B6B2F,#F3DFA6 30%,#C9A45C 55%,#F3DFA6 80%,#8B6B2F);background-size:200% auto;-webkit-background-clip:text;background-clip:text;color:transparent!important;animation:sheen 8s linear infinite}
img[src*="assets/img/"]{transition:transform .8s cubic-bezier(.2,.7,.2,1),filter .8s ease}
img[src*="assets/img/"]:hover{transform:scale(1.015);filter:brightness(1.05)}
@media (prefers-reduced-motion:reduce){[data-fx]>div>*,.featured,section[style*="background: #C9A45C"],[data-count]{animation:none!important}.lux-card,.lux-card:hover{transform:none!important}}
@media (prefers-reduced-motion:reduce){span[style*="background-clip: text"],.fx-veins path{animation:none}.reveal{opacity:1;transform:none;transition:none}}
*{box-sizing:border-box}
body{margin:0;background:#0B0B0C}
a{color:#C9A45C}a:hover{color:#E2C68A}
details summary{cursor:pointer;list-style:none}
details summary::-webkit-details-marker{display:none}
img{max-width:100%}
.topic-btn{min-height:44px;padding:10px 20px;border-radius:999px;font:500 14px Jost,sans-serif;cursor:pointer;border:1px solid #3A362F;background:transparent;color:#D9D5CC}
.topic-btn[aria-pressed="true"]{border-color:#C9A45C;background:#C9A45C;color:#0B0B0C}
[data-picture-slot]{position:relative}
.preview-bar{background:#C9A45C;color:#0B0B0C;font:600 13px Inter,sans-serif;text-align:center;padding:8px 16px}
@media (max-width:640px){h1{font-size:40px!important;line-height:1.1!important}h2{font-size:32px!important}
 form[style*="grid-template-columns: repeat(2"]{grid-template-columns:1fr!important}}
"""


def speed(content):
    """Mobile speed: lazy-load images below the header, and only load the long launch video when it scrolls into view."""
    head_end = content.find("</header>")
    head, rest = (content[:head_end], content[head_end:]) if head_end > -1 else ("", content)
    rest = re.sub(r'<img(?![^>]*\bloading=)', '<img loading="lazy" decoding="async"', rest)
    rest = rest.replace('<video autoplay muted loop playsinline controls preload="auto"', '<video data-lazy-autoplay muted loop playsinline controls preload="none"')
    return head + rest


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
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&amp;family=Jost:wght@300;400;500;600&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="{css}">
<script src="{meta_js}" defer></script>
<script type="application/ld+json">{schema}</script>
</head>
<body>
{bar}{content}
{script}
</body>
</html>
""".format(title=html.escape(title), desc=html.escape(desc), robots=robots, url=SITE + "/" + path, site=SITE,
           icon=icon, css=css_href, meta_js=rel(path, "assets/js/lmg-meta.js"), schema=json.dumps(schema, ensure_ascii=False), bar=bar, content=content, script=SCRIPT)

QUIZ_BANNER = (
    '<section aria-label="Find your program" style="background: #121211; border-top: 1px solid #2A2722">'
    '<div style="max-width: 900px; margin: 0 auto; padding: 64px 32px; display: flex; flex-direction: column; gap: 14px; align-items: center; text-align: center">'
    '<span style="color: #C9A45C; font-size: 12px; letter-spacing: 0.24em; text-transform: uppercase">Not sure where to start?</span>'
    '<h2 style="margin: 0; font-family: Cinzel, Georgia, serif; font-weight: 500; font-size: 34px; line-height: 1.2; text-transform: uppercase">Find your program in 2 minutes</h2>'
    '<p style="margin: 0; color: #D9D5CC; max-width: 620px">Answer six quick questions and we will match you with the program and membership that fit your goals. Then book your free consultation.</p>'
    '<div style="display: flex; flex-wrap: wrap; gap: 14px; justify-content: center"><a href="Quiz.dc.html" style="background: linear-gradient(120deg, #8B6B2F, #C9A45C 38%, #F3DFA6 52%, #C9A45C 66%, #8B6B2F); color: #140F04; border-radius: 999px; text-transform: uppercase; letter-spacing: 0.12em; font-size: 13px; text-decoration: none; font-weight: 600; padding: 16px 26px">Take the 2-minute quiz</a>'
    '<a href="Main.dc.html#book" style="border: 1px solid #C9A45C; border-radius: 999px; text-transform: uppercase; letter-spacing: 0.12em; font-size: 13px; background: rgba(5,5,5,0.4); color: #F5F3EE; text-decoration: none; padding: 15px 26px">Book a free consultation</a></div>'
    '</div></section>\n')


def main():
    header = body_of(read("Header.dc.html"))
    footer = body_of(read("Footer.dc.html"))
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    with open(os.path.join(OUT, "assets", "site.css"), "w") as f:
        f.write(CSS)
    os.makedirs(os.path.join(OUT, "assets", "js"), exist_ok=True)
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "js", "lmg-meta.js"), os.path.join(OUT, "assets", "js", "lmg-meta.js"))
    for asset in LOGO_SRC.values():
        os.makedirs(os.path.dirname(os.path.join(OUT, asset)), exist_ok=True)
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), asset), os.path.join(OUT, asset))
    for name, (path, title, desc) in PAGES.items():
        content = body_of(read(name))
        content = re.sub(r'<dc-import name="Header"[^>]*></dc-import>', header, content)
        if name.endswith("Article.dc.html") or name.startswith("Pep_"):
            content = re.sub(r'<dc-import name="Footer"[^>]*></dc-import>', QUIZ_BANNER + footer, content)
        content = re.sub(r'<dc-import name="Footer"[^>]*></dc-import>', footer, content)
        content = render_page(name, content)
        if not name.endswith("Article.dc.html") and not name.startswith("Pep_") and name != "FAQHub.dc.html":
            content = content.replace("<section", "<section data-fx", 1)
        content = fix_links(content, path)
        content = tag_cards(content)
        content = speed(content)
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
        f.write("# Luxury Medical Group\n\n> Team-guided concierge wellness clinic based in Denver, Colorado, providing medical weight management, peptide therapy and hormone support by telehealth across the United States and internationally where legally permitted. Orders are cold-shipped to patients' homes. Medical director: Dr. James O. Hill II, DO. Memberships $499-$999 per month; lab panel is a one-time $300 purchase. Cash-pay.\n\n## Key pages\n")
        for n, (p, t, d) in PAGES.items():
            if n in NOINDEX_ALWAYS:
                continue
            f.write("- [%s](%s/%s): %s\n" % (re.sub(r"\s*\|.*", "", t), SITE, p, d))
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    if PRODUCTION:
        write_redirects()


# Old live-site URLs -> new pages (301). Pages that must keep working as-is at launch
# (booking.html, thank-you.html, privacy.html, hipaa.html and the partner referral pages
# jesse/karmel/sophia/Authentic/fit-responder) are copied over unchanged, not redirected.
REDIRECTS = {
    "/index.html": "/",
    "/about.html": "/about/",
    "/calculator.html": "/patient-tools/dosing-calculator/",
    "/wellness-partner.html": "/partners/",
    "/sema.html": "/medical-weight-loss/",
    "/tirze.html": "/medical-weight-loss/",
    "/reta.html": "/learn/retatrutide-fda-approval-status/",
    "/triple-stack.html": "/memberships-pricing/",
    "/quad-stack.html": "/memberships-pricing/",
    "/silver.html": "/memberships-pricing/",
    "/gold.html": "/memberships-pricing/",
    "/platinum.html": "/memberships-pricing/",
    "/jessebackup.html": "/",
    "/jesseold.html": "/",
}


def write_redirects():
    """301s for every host: vercel.json (Vercel), _redirects (Netlify / Cloudflare Pages),
    and instant-redirect HTML files for GitHub Pages, which cannot send real 301s."""
    with open(os.path.join(OUT, "vercel.json"), "w") as f:
        json.dump({"cleanUrls": False, "trailingSlash": True,
                   "redirects": [{"source": a, "destination": b, "permanent": True} for a, b in REDIRECTS.items()]}, f, indent=2)
    with open(os.path.join(OUT, "_redirects"), "w") as f:
        for a, b in REDIRECTS.items():
            f.write("%s %s 301\n" % (a, b))
    for a, b in REDIRECTS.items():
        if a == "/index.html":
            continue
        url = SITE + b
        with open(os.path.join(OUT, a.lstrip("/")), "w", encoding="utf-8") as f:
            f.write('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved | Luxury Medical Group</title>'
                    '<link rel="canonical" href="%s"><meta name="robots" content="noindex, follow">'
                    '<meta http-equiv="refresh" content="0; url=%s"><script>location.replace("%s"+location.search+location.hash)</script>'
                    '</head><body><p>This page has moved to <a href="%s">%s</a>.</p></body></html>' % (url, b, b, b, url))


main()
